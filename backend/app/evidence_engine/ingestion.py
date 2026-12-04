import csv
import hashlib
import io
import json
import re
from pathlib import Path
from typing import Any
from pypdf import PdfReader

SOURCE_DEFAULT_RELIABILITY = {
    "independently_verified": 95.0,
    "external_api": 85.0,
    "public_dataset": 80.0,
    "system_generated": 75.0,
    "uploaded_document": 55.0,
    "user_provided": 45.0,
}


def compute_sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_uploaded_file(filename: str, content: bytes) -> dict[str, Any]:
    """Parse CSV, JSON, PDF, or TXT into structured preview, columns, duplicates, and candidate facts."""
    ext = Path(filename).suffix.lower()
    if ext == ".csv":
        return _parse_csv(content)
    if ext == ".json":
        return _parse_json(content)
    if ext == ".pdf":
        return _parse_pdf(content)
    if ext == ".txt":
        return _parse_txt(content)
    raise ValueError(f"Unsupported file extension: {ext}")


def _parse_csv(content: bytes) -> dict[str, Any]:
    text = content.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    columns = list(reader.fieldnames or [])
    seen = set()
    duplicates = 0
    missing_counts: dict[str, int] = {c: 0 for c in columns}
    for row in rows:
        key = tuple((k, row.get(k, "")) for k in columns)
        if key in seen:
            duplicates += 1
        seen.add(key)
        for col in columns:
            val = row.get(col)
            if val is None or str(val).strip() == "":
                missing_counts[col] += 1

    candidate_evidence = []
    if rows:
        first_row = rows[0]
        for col, val in first_row.items():
            if val is not None and str(val).strip() != "":
                vtype = _infer_value_type(str(val))
                candidate_evidence.append(
                    {
                        "attribute_key": _normalize_key(col),
                        "value": str(val).strip(),
                        "value_type": vtype,
                        "evidence_content": f"CSV column '{col}' = {val}",
                        "source_type": "uploaded_document",
                        "verification_status": "UNVERIFIED",
                    }
                )

    return {
        "file_type": "csv",
        "row_count": len(rows),
        "columns": columns,
        "duplicate_rows": duplicates,
        "missing_values": missing_counts,
        "preview": rows[:10],
        "candidate_evidence": candidate_evidence,
    }


def _parse_json(content: bytes) -> dict[str, Any]:
    data = json.loads(content.decode("utf-8", errors="replace"))
    records = data if isinstance(data, list) else [data]
    columns = sorted({k for rec in records if isinstance(rec, dict) for k in rec.keys()})
    candidate_evidence = []
    if records and isinstance(records[0], dict):
        for k, v in records[0].items():
            if v is not None and str(v).strip() != "":
                candidate_evidence.append(
                    {
                        "attribute_key": _normalize_key(k),
                        "value": v,
                        "value_type": _infer_value_type(str(v)),
                        "evidence_content": f"JSON field '{k}' = {v}",
                        "source_type": "uploaded_document",
                        "verification_status": "UNVERIFIED",
                    }
                )
    return {
        "file_type": "json",
        "row_count": len(records),
        "columns": columns,
        "duplicate_rows": 0,
        "missing_values": {},
        "preview": records[:10],
        "candidate_evidence": candidate_evidence,
    }


def _parse_pdf(content: bytes) -> dict[str, Any]:
    reader = PdfReader(io.BytesIO(content))
    pages = [page.extract_text() or "" for page in reader.pages]
    full_text = "\n".join(pages).strip()
    facts = _extract_key_value_lines(full_text)
    return {
        "file_type": "pdf",
        "row_count": len(reader.pages),
        "columns": ["page_text"],
        "duplicate_rows": 0,
        "missing_values": {},
        "preview": [{"page": i + 1, "text": p[:500]} for i, p in enumerate(pages[:5])],
        "candidate_evidence": facts,
    }


def _parse_txt(content: bytes) -> dict[str, Any]:
    text = content.decode("utf-8", errors="replace")
    facts = _extract_key_value_lines(text)
    lines = [line for line in text.splitlines() if line.strip()]
    return {
        "file_type": "txt",
        "row_count": len(lines),
        "columns": ["line"],
        "duplicate_rows": 0,
        "missing_values": {},
        "preview": lines[:15],
        "candidate_evidence": facts,
    }


def _extract_key_value_lines(text: str) -> list[dict[str, Any]]:
    facts = []
    for line in text.splitlines():
        match = re.match(r"^\s*([A-Za-z0-9_ \-]{2,50})\s*[:=]\s*(.+?)\s*$", line)
        if match:
            key, val = match.group(1).strip(), match.group(2).strip()
            facts.append(
                {
                    "attribute_key": _normalize_key(key),
                    "value": val,
                    "value_type": _infer_value_type(val),
                    "evidence_content": f"{key}: {val}",
                    "source_type": "uploaded_document",
                    "verification_status": "UNVERIFIED",
                }
            )
    return facts


def _normalize_key(raw: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", raw.strip().lower()).strip("_")


def _infer_value_type(val: str) -> str:
    cleaned = re.sub(r"[₹$,\s]", "", val)
    try:
        float(cleaned)
        return "numeric"
    except ValueError:
        pass
    if re.match(r"^\d{4}-\d{2}-\d{2}", val):
        return "date"
    if val.lower() in {"approved", "rejected", "pending", "active", "inactive", "verified", "valid", "invalid", "true", "false"}:
        return "status"
    return "categorical"
