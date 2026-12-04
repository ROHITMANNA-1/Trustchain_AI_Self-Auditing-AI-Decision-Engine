from typing import Any

POSITIVE_OUTCOMES = {"repaid", "valid", "successful", "approved_correct", "true", "1"}
NEGATIVE_OUTCOMES = {"defaulted", "invalid", "unsuccessful", "rejected_correct", "false", "0"}


def evaluate_outcome_and_attribute(
    decision_category: str,
    observed_outcome: str,
    evidence_items: list[Any],
    conflicts: list[Any],
    missing_items: list[Any],
) -> dict[str, Any]:
    norm = observed_outcome.strip().lower()
    if norm in POSITIVE_OUTCOMES:
        actual_binary = 1
    elif norm in NEGATIVE_OUTCOMES:
        actual_binary = 0
    else:
        actual_binary = None

    if actual_binary is None:
        prediction_correct = None
        prediction_error = None
    elif decision_category == "APPROVE":
        prediction_correct = actual_binary == 1
        prediction_error = 0.0 if prediction_correct else 1.0
    elif decision_category == "REJECT":
        prediction_correct = actual_binary == 0
        prediction_error = 0.0 if prediction_correct else 1.0
    else:
        # REVIEW or INSUFFICIENT_EVIDENCE
        prediction_correct = None
        prediction_error = 0.5

    attributions: list[dict[str, Any]] = []
    if prediction_correct is False or (prediction_error is not None and prediction_error > 0.4):
        if missing_items:
            attributions.append(
                {
                    "attribution_category": "incomplete_evidence",
                    "confidence_level": "MEASURED_PATTERN",
                    "description": f"{len(missing_items)} missing information field(s) existed at decision time.",
                    "supporting_signals": [m.field_name for m in missing_items],
                }
            )
        if conflicts:
            attributions.append(
                {
                    "attribution_category": "contradictory_evidence",
                    "confidence_level": "MEASURED_PATTERN",
                    "description": f"{len(conflicts)} unresolved conflict(s) existed at decision time.",
                    "supporting_signals": [c.attribute_key for c in conflicts],
                }
            )
        low_rel = [ev for ev in evidence_items if ev.reliability_score < 60 or ev.verification_status != "VERIFIED"]
        if low_rel:
            attributions.append(
                {
                    "attribution_category": "unreliable_source",
                    "confidence_level": "POSSIBLE_CAUSE",
                    "description": f"{len(low_rel)} unverified or low-reliability evidence item(s) influenced the assessment.",
                    "supporting_signals": [ev.attribute_key for ev in low_rel],
                }
            )
        if not attributions:
            attributions.append(
                {
                    "attribution_category": "unanticipated_external_event",
                    "confidence_level": "POSSIBLE_CAUSE",
                    "description": "No structural evidence gaps or conflicts were recorded; outcome divergence may reflect distribution shift or external factors.",
                    "supporting_signals": [observed_outcome],
                }
            )

    return {
        "actual_binary": actual_binary,
        "prediction_correct": prediction_correct,
        "prediction_error": prediction_error,
        "attributions": attributions,
    }
