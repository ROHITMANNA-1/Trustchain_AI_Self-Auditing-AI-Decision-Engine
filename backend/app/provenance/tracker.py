from datetime import datetime, timezone
from typing import Any
from app.evidence_engine.ingestion import SOURCE_DEFAULT_RELIABILITY


def build_provenance_record(
    source_name: str,
    source_type: str,
    source_reference: str,
    verification_status: str,
    raw_value: Any,
    normalized_value: str,
    extra_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a complete lineage & transformation record for an evidence item.
    Never upgrades user-provided or uploaded evidence to VERIFIED automatically.
    """
    base_reliability = SOURCE_DEFAULT_RELIABILITY.get(source_type, 50.0)
    if verification_status == "VERIFIED" and source_type != "independently_verified":
        # Preserve distinction: verified flag raises effective trust, but source origin remains transparent
        effective_reliability = min(95.0, base_reliability + 25.0)
    elif verification_status == "DISPUTED":
        effective_reliability = max(10.0, base_reliability - 30.0)
    else:
        effective_reliability = base_reliability

    transformations = [
        {
            "step": "ingestion",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "raw_value": str(raw_value),
            "normalized_value": normalized_value,
        }
    ]

    return {
        "origin": source_name,
        "source_type": source_type,
        "source_reference": source_reference,
        "verification_status": verification_status,
        "base_source_reliability": base_reliability,
        "effective_reliability": effective_reliability,
        "transformations": transformations,
        "custom_metadata": extra_metadata or {},
    }
