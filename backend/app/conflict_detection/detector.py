import re
from typing import Any


def normalize_evidence_value(raw_value: Any, value_type: str) -> str:
    s = str(raw_value).strip()
    if value_type == "numeric":
        cleaned = re.sub(r"[₹$,\s]", "", s)
        try:
            num = float(cleaned)
            return f"{num:.2f}"
        except ValueError:
            return s.lower()
    if value_type in {"categorical", "status", "string"}:
        return s.lower()
    if value_type == "date":
        return s[:10]
    return s


def detect_conflicts(evidence_records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Compare normalized evidence items sharing the same attribute_key.
    Supports numeric, categorical, date, status, and duplicate inconsistencies.
    """
    by_attr: dict[str, list[dict[str, Any]]] = {}
    for ev in evidence_records:
        key = ev["attribute_key"]
        by_attr.setdefault(key, []).append(ev)

    conflicts: list[dict[str, Any]] = []
    for attr_key, items in by_attr.items():
        if len(items) < 2:
            continue
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a = items[i]
                b = items[j]
                conflict = _compare_pair(attr_key, a, b)
                if conflict:
                    conflicts.append(conflict)
    return conflicts


def _compare_pair(attr_key: str, a: dict[str, Any], b: dict[str, Any]) -> dict[str, Any] | None:
    val_a = a["normalized_value"]
    val_b = b["normalized_value"]
    vtype = a.get("value_type", "string")

    if val_a == val_b:
        return None

    # Numeric comparison
    if vtype == "numeric" or b.get("value_type") == "numeric":
        try:
            num_a = float(re.sub(r"[₹$,\s]", "", str(val_a)))
            num_b = float(re.sub(r"[₹$,\s]", "", str(val_b)))
            denom = max(abs(num_a), abs(num_b), 1.0)
            rel_diff = abs(num_a - num_b) / denom
            if rel_diff <= 0.02:
                return None  # Within 2% rounding tolerance
            if rel_diff >= 0.35:
                severity = "CRITICAL"
                score = min(100.0, round(rel_diff * 100.0, 2))
            elif rel_diff >= 0.15:
                severity = "HIGH"
                score = round(rel_diff * 100.0, 2)
            elif rel_diff >= 0.05:
                severity = "MEDIUM"
                score = round(rel_diff * 100.0, 2)
            else:
                severity = "LOW"
                score = round(rel_diff * 100.0, 2)

            return {
                "evidence_a_id": a["id"],
                "evidence_b_id": b["id"],
                "attribute_key": attr_key,
                "conflict_type": "numeric",
                "severity": severity,
                "severity_score": score,
                "explanation": (
                    f"Numeric contradiction on '{attr_key}': "
                    f"'{a.get('source_name', 'Source A')}' reports {num_a:,.2f} whereas "
                    f"'{b.get('source_name', 'Source B')}' reports {num_b:,.2f} "
                    f"({rel_diff * 100:.1f}% variance)."
                ),
                "decision_impact": (
                    "Critical financial/numeric variance blocks automated approval and requires "
                    "independent verification or manual review."
                    if severity in {"CRITICAL", "HIGH"}
                    else "Moderate numeric variance reduces consistency confidence."
                ),
            }
        except ValueError:
            pass

    # Date conflict
    if vtype == "date" or b.get("value_type") == "date":
        return {
            "evidence_a_id": a["id"],
            "evidence_b_id": b["id"],
            "attribute_key": attr_key,
            "conflict_type": "date",
            "severity": "HIGH",
            "severity_score": 75.0,
            "explanation": f"Date mismatch on '{attr_key}': '{val_a}' vs '{val_b}'.",
            "decision_impact": "Timeline inconsistency requires verification before final decision.",
        }

    # Status conflict
    if vtype == "status" or b.get("value_type") == "status":
        return {
            "evidence_a_id": a["id"],
            "evidence_b_id": b["id"],
            "attribute_key": attr_key,
            "conflict_type": "status",
            "severity": "CRITICAL",
            "severity_score": 90.0,
            "explanation": f"Status contradiction on '{attr_key}': '{val_a}' vs '{val_b}'.",
            "decision_impact": "Conflicting status indicators block automated decisioning.",
        }

    # Categorical / general conflict
    return {
        "evidence_a_id": a["id"],
        "evidence_b_id": b["id"],
        "attribute_key": attr_key,
        "conflict_type": "categorical",
        "severity": "MEDIUM",
        "severity_score": 60.0,
        "explanation": f"Categorical mismatch on '{attr_key}': '{val_a}' vs '{val_b}'.",
        "decision_impact": "Conflicting attribute values reduce evidence consistency score.",
    }
