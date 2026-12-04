from typing import Any
import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import brier_score_loss

DEFAULT_CONFIDENCE_WEIGHTS = {
    "evidence_quality": 0.25,
    "source_reliability": 0.20,
    "completeness": 0.15,
    "consistency": 0.15,
    "policy_coverage": 0.15,
    "model_reliability": 0.10,
}

MIN_CALIBRATION_SAMPLES = 30


def classify_confidence(score: float) -> str:
    if score >= 85.0:
        return "Very High"
    if score >= 70.0:
        return "High"
    if score >= 50.0:
        return "Moderate"
    if score >= 30.0:
        return "Low"
    return "Insufficient"


def compute_heuristic_confidence(
    evidence_records: list[dict[str, Any]],
    conflicts: list[dict[str, Any]],
    missing_items: list[dict[str, Any]],
    rules_evaluated: list[dict[str, Any]],
    custom_weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    weights = dict(DEFAULT_CONFIDENCE_WEIGHTS)
    if custom_weights:
        for k, v in custom_weights.items():
            if k in weights and v >= 0:
                weights[k] = float(v)
        total_w = sum(weights.values())
        if total_w > 0:
            weights = {k: round(v / total_w, 4) for k, v in weights.items()}

    if not evidence_records:
        return {
            "overall_score": 0.0,
            "confidence_category": "Insufficient",
            "score_type": "heuristic",
            "evidence_quality": 0.0,
            "source_reliability": 0.0,
            "completeness": 0.0,
            "consistency": 0.0,
            "policy_coverage": 0.0,
            "model_reliability": 50.0,
            "weights_used": weights,
            "positive_contributors": [],
            "negative_contributors": ["No evidence records provided"],
            "uncertainty_factors": ["Complete absence of verifiable evidence"],
            "limitations": "Heuristic engineering score (not a calibrated statistical probability).",
        }

    # 1. Evidence quality (verification + reliability)
    qual_scores = []
    for ev in evidence_records:
        base = float(ev.get("reliability_score", 50.0))
        vstatus = ev.get("verification_status", "UNVERIFIED")
        if vstatus == "VERIFIED":
            qual_scores.append(min(100.0, base + 15.0))
        elif vstatus == "DISPUTED":
            qual_scores.append(max(5.0, base - 35.0))
        else:
            qual_scores.append(base * 0.85)
    evidence_quality = round(sum(qual_scores) / len(qual_scores), 2)

    # 2. Source reliability
    source_reliability = round(
        sum(float(ev.get("reliability_score", 50.0)) for ev in evidence_records) / len(evidence_records),
        2,
    )

    # 3. Completeness
    mandatory_missing = [m for m in missing_items if m.get("importance") == "MANDATORY"]
    recommended_missing = [m for m in missing_items if m.get("importance") == "RECOMMENDED"]
    completeness = max(
        0.0,
        round(100.0 - len(mandatory_missing) * 35.0 - len(recommended_missing) * 12.0, 2),
    )

    # 4. Consistency
    conflict_penalty = 0.0
    for c in conflicts:
        sev = c.get("severity", "MEDIUM")
        if sev == "CRITICAL":
            conflict_penalty += 45.0
        elif sev == "HIGH":
            conflict_penalty += 30.0
        elif sev == "MEDIUM":
            conflict_penalty += 15.0
        else:
            conflict_penalty += 5.0
    consistency = max(0.0, round(100.0 - conflict_penalty, 2))

    # 5. Policy coverage
    if rules_evaluated:
        evaluable = sum(1 for r in rules_evaluated if r.get("status") != "MISSING_INPUT")
        policy_coverage = round((evaluable / len(rules_evaluated)) * 100.0, 2)
    else:
        policy_coverage = 75.0

    # 6. Model reliability (deterministic rule engine baseline + evidence volume)
    model_reliability = round(min(90.0, 65.0 + len(evidence_records) * 3.0), 2)

    overall = (
        weights["evidence_quality"] * evidence_quality
        + weights["source_reliability"] * source_reliability
        + weights["completeness"] * completeness
        + weights["consistency"] * consistency
        + weights["policy_coverage"] * policy_coverage
        + weights["model_reliability"] * model_reliability
    )

    # Critical evidence safeguards
    if mandatory_missing:
        overall = min(overall, 45.0)
    if any(c.get("severity") == "CRITICAL" for c in conflicts):
        overall = min(overall, 48.0)

    overall = round(max(0.0, min(100.0, overall)), 2)

    positives = []
    negatives = []
    uncertainty = []

    if evidence_quality >= 75:
        positives.append(f"Strong evidence quality ({evidence_quality:.1f}/100)")
    else:
        negatives.append(f"Suboptimal evidence quality ({evidence_quality:.1f}/100)")

    if not conflicts:
        positives.append("No contradictions detected across evidence sources")
    else:
        negatives.append(f"{len(conflicts)} conflict(s) detected reducing consistency to {consistency:.1f}/100")
        uncertainty.append("Unresolved contradictions across data sources")

    if not mandatory_missing:
        positives.append("All mandatory domain fields are present")
    else:
        negatives.append(f"{len(mandatory_missing)} mandatory field(s) missing")
        uncertainty.append("Incomplete mandatory documentation")

    unverified_count = sum(1 for ev in evidence_records if ev.get("verification_status") != "VERIFIED")
    if unverified_count > 0:
        uncertainty.append(f"{unverified_count} of {len(evidence_records)} evidence items are unverified")

    return {
        "overall_score": overall,
        "confidence_category": classify_confidence(overall),
        "score_type": "heuristic",
        "evidence_quality": evidence_quality,
        "source_reliability": source_reliability,
        "completeness": completeness,
        "consistency": consistency,
        "policy_coverage": policy_coverage,
        "model_reliability": model_reliability,
        "weights_used": weights,
        "positive_contributors": positives,
        "negative_contributors": negatives,
        "uncertainty_factors": uncertainty,
        "limitations": (
            "Weights are initial engineering defaults (0.25/0.20/0.15/0.15/0.15/0.10). "
            "This heuristic score is not a statistically calibrated probability."
        ),
    }


def compute_calibration_metrics(
    confidences_0_to_1: list[float],
    outcomes_binary: list[int],
    n_bins: int = 10,
) -> dict[str, Any]:
    """Compute Brier score, ECE, reliability bins, and isotonic fit when N >= MIN_CALIBRATION_SAMPLES."""
    n = len(confidences_0_to_1)
    if n < MIN_CALIBRATION_SAMPLES:
        return {
            "sufficient_samples": False,
            "sample_size": n,
            "minimum_required": MIN_CALIBRATION_SAMPLES,
            "brier_score": None,
            "ece_score": None,
            "reliability_bins": [],
            "message": f"Insufficient observed outcomes ({n}/{MIN_CALIBRATION_SAMPLES} required) for reliable calibration.",
        }

    probs = np.clip(np.array(confidences_0_to_1, dtype=float), 0.0, 1.0)
    y_true = np.array(outcomes_binary, dtype=int)
    brier = float(brier_score_loss(y_true, probs))

    bins = np.linspace(0.0, 1.0, n_bins + 1)
    ece = 0.0
    reliability_bins = []
    for i in range(n_bins):
        mask = (probs >= bins[i]) & (probs < bins[i + 1] if i < n_bins - 1 else probs <= bins[i + 1])
        count = int(np.sum(mask))
        if count > 0:
            avg_conf = float(np.mean(probs[mask]))
            avg_acc = float(np.mean(y_true[mask]))
            ece += (count / n) * abs(avg_acc - avg_conf)
            reliability_bins.append(
                {
                    "bin_lower": round(float(bins[i]), 2),
                    "bin_upper": round(float(bins[i + 1]), 2),
                    "count": count,
                    "mean_predicted_confidence": round(avg_conf, 4),
                    "observed_accuracy": round(avg_acc, 4),
                }
            )

    iso = IsotonicRegression(out_of_bounds="clip")
    iso.fit(probs, y_true)

    return {
        "sufficient_samples": True,
        "sample_size": n,
        "minimum_required": MIN_CALIBRATION_SAMPLES,
        "brier_score": round(brier, 4),
        "ece_score": round(float(ece), 4),
        "reliability_bins": reliability_bins,
        "isotonic_x_thresholds": [round(float(x), 4) for x in iso.X_thresholds_],
        "isotonic_y_thresholds": [round(float(y), 4) for y in iso.y_thresholds_],
        "message": "Calibration metrics computed from observed outcomes.",
    }
