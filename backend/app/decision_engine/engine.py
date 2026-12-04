import re
from typing import Any
from app.conflict_detection.detector import detect_conflicts, normalize_evidence_value
from app.decision_engine.missing_info import detect_missing_information
from app.confidence.scorer import compute_heuristic_confidence

DEFAULT_DOMAIN_POLICIES: dict[str, dict[str, Any]] = {
    "financial_risk": {
        "code": "FIN_RISK_V1",
        "name": "Financial Risk Standard Policy",
        "version": "1.0",
        "mandatory_fields": ["monthly_income", "employment_status"],
        "rules": [
            {
                "id": "FIN-01",
                "name": "Minimum Monthly Income",
                "attribute": "monthly_income",
                "operator": ">=",
                "threshold": 25000,
                "severity": "mandatory",
                "on_fail": "REJECT",
            },
            {
                "id": "FIN-02",
                "name": "Credit Score Threshold",
                "attribute": "credit_score",
                "operator": ">=",
                "threshold": 650,
                "severity": "warning",
                "on_fail": "REVIEW",
            },
            {
                "id": "FIN-03",
                "name": "Debt-to-Income Ratio Ceiling",
                "attribute": "debt_to_income_ratio",
                "operator": "<=",
                "threshold": 0.45,
                "severity": "escalation",
                "on_fail": "REVIEW",
            },
        ],
    },
    "insurance_claims": {
        "code": "INS_CLAIM_V1",
        "name": "Insurance Claims Standard Policy",
        "version": "1.0",
        "mandatory_fields": ["policy_number", "incident_date", "claim_amount"],
        "rules": [
            {
                "id": "INS-01",
                "name": "Maximum Auto-Approval Claim Amount",
                "attribute": "claim_amount",
                "operator": "<=",
                "threshold": 250000,
                "severity": "escalation",
                "on_fail": "REVIEW",
            },
            {
                "id": "INS-02",
                "name": "Policy Status Active",
                "attribute": "policy_status",
                "operator": "==",
                "threshold": "active",
                "severity": "mandatory",
                "on_fail": "REJECT",
            },
        ],
    },
    "enterprise_decision": {
        "code": "ENT_DEC_V1",
        "name": "Enterprise Governance Standard Policy",
        "version": "1.0",
        "mandatory_fields": ["business_justification", "risk_owner"],
        "rules": [
            {
                "id": "ENT-01",
                "name": "Budget Impact Cap",
                "attribute": "budget_impact",
                "operator": "<=",
                "threshold": 500000,
                "severity": "escalation",
                "on_fail": "REVIEW",
            }
        ],
    },
}


def _to_float(val: Any) -> float | None:
    try:
        cleaned = re.sub(r"[₹$,\s]", "", str(val))
        return float(cleaned)
    except (ValueError, TypeError):
        return None


def evaluate_rule(rule: dict[str, Any], evidence_by_attr: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    attr = rule["attribute"]
    op = rule["operator"]
    threshold = rule["threshold"]
    items = evidence_by_attr.get(attr, [])

    if not items:
        return {
            "rule_id": rule["id"],
            "rule_name": rule["name"],
            "attribute": attr,
            "severity": rule["severity"],
            "status": "MISSING_INPUT",
            "passed": None,
            "detail": f"No evidence supplied for '{attr}'.",
        }

    # Prefer verified or highest-reliability item when evaluating
    best_item = sorted(
        items,
        key=lambda x: (1 if x.get("verification_status") == "VERIFIED" else 0, x.get("reliability_score", 0)),
        reverse=True,
    )[0]
    raw_val = best_item["normalized_value"]

    passed = False
    if op in {">=", "<=", ">", "<"}:
        num_val = _to_float(raw_val)
        num_thr = _to_float(threshold)
        if num_val is None or num_thr is None:
            passed = False
        elif op == ">=":
            passed = num_val >= num_thr
        elif op == "<=":
            passed = num_val <= num_thr
        elif op == ">":
            passed = num_val > num_thr
        elif op == "<":
            passed = num_val < num_thr
    elif op == "==":
        passed = str(raw_val).lower() == str(threshold).lower()
    elif op == "!=":
        passed = str(raw_val).lower() != str(threshold).lower()

    return {
        "rule_id": rule["id"],
        "rule_name": rule["name"],
        "attribute": attr,
        "severity": rule["severity"],
        "status": "PASSED" if passed else "VIOLATED",
        "passed": passed,
        "observed_value": raw_val,
        "threshold": threshold,
        "on_fail": rule.get("on_fail", "REVIEW"),
        "detail": (
            f"Rule '{rule['name']}' passed ({attr} = {raw_val} {op} {threshold})."
            if passed
            else f"Rule '{rule['name']}' violated ({attr} = {raw_val}, expected {op} {threshold})."
        ),
    }


def run_decision_pipeline(
    domain: str,
    evidence_records: list[dict[str, Any]],
    policy_config: dict[str, Any] | None = None,
    confidence_weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Execute deterministic conflict detection, missing info check, policy evaluation,
    decision synthesis, and heuristic confidence scoring.
    """
    policy = policy_config or DEFAULT_DOMAIN_POLICIES.get(domain, DEFAULT_DOMAIN_POLICIES["enterprise_decision"])
    reasoning_trace: list[dict[str, Any]] = []

    # Step 1: Normalize
    for ev in evidence_records:
        if "normalized_value" not in ev:
            ev["normalized_value"] = normalize_evidence_value(ev.get("value", ev.get("evidence_content", "")), ev.get("value_type", "string"))

    reasoning_trace.append({
        "stage": "evidence_normalization",
        "summary": f"Normalized {len(evidence_records)} evidence item(s) for domain '{domain}'.",
    })

    # Step 2: Conflict Detection
    conflicts = detect_conflicts(evidence_records)
    conflicting_ids = set()
    for c in conflicts:
        conflicting_ids.add(c["evidence_a_id"])
        conflicting_ids.add(c["evidence_b_id"])
    for ev in evidence_records:
        if ev["id"] in conflicting_ids:
            ev["supporting_or_conflicting"] = "CONFLICTING"
        else:
            ev["supporting_or_conflicting"] = "SUPPORTING"

    reasoning_trace.append({
        "stage": "conflict_detection",
        "summary": f"Detected {len(conflicts)} contradiction(s) across evidence items.",
        "conflicts_found": len(conflicts),
    })

    # Step 3: Missing Information Detection
    missing_items = detect_missing_information(
        domain=domain,
        evidence_records=evidence_records,
        custom_mandatory=policy.get("mandatory_fields"),
    )
    mandatory_missing = [m for m in missing_items if m["importance"] == "MANDATORY"]
    reasoning_trace.append({
        "stage": "missing_information",
        "summary": f"Identified {len(missing_items)} missing field(s) ({len(mandatory_missing)} mandatory).",
    })

    # Step 4: Policy Evaluation
    by_attr: dict[str, list[dict[str, Any]]] = {}
    for ev in evidence_records:
        by_attr.setdefault(ev["attribute_key"], []).append(ev)

    rules_evaluated = [evaluate_rule(r, by_attr) for r in policy.get("rules", [])]
    violated_mandatory = [r for r in rules_evaluated if r["status"] == "VIOLATED" and r["severity"] == "mandatory"]
    violated_review = [r for r in rules_evaluated if r["status"] == "VIOLATED" and r["severity"] != "mandatory"]

    reasoning_trace.append({
        "stage": "policy_evaluation",
        "summary": f"Evaluated {len(rules_evaluated)} policy rule(s) under '{policy.get('name', 'Policy')}'.",
        "violations": len(violated_mandatory) + len(violated_review),
    })

    # Step 5: Decision Synthesis (Safe & Deterministic)
    critical_or_high_conflicts = [c for c in conflicts if c["severity"] in {"CRITICAL", "HIGH"}]

    if not evidence_records or mandatory_missing:
        decision_category = "INSUFFICIENT_EVIDENCE"
        explanation = (
            f"Decision cannot be finalized: {len(mandatory_missing)} mandatory evidence field(s) missing "
            f"({', '.join(m['field_name'] for m in mandatory_missing) or 'none'})."
        )
    elif critical_or_high_conflicts:
        decision_category = "REVIEW"
        explanation = (
            f"Routed to REVIEW due to {len(critical_or_high_conflicts)} unresolved high/critical "
            f"contradiction(s): {critical_or_high_conflicts[0]['explanation']}"
        )
    elif violated_mandatory:
        decision_category = "REJECT"
        explanation = (
            f"Rejected due to mandatory policy violation(s): "
            f"{'; '.join(r['detail'] for r in violated_mandatory)}"
        )
    elif violated_review or conflicts:
        decision_category = "REVIEW"
        explanation = (
            "Routed to REVIEW due to policy warning/escalation triggers or minor evidence conflicts."
        )
    else:
        decision_category = "APPROVE"
        explanation = (
            "All mandatory evidence is present, no contradictions were detected, and all active policy rules passed."
        )

    reasoning_trace.append({
        "stage": "decision_synthesis",
        "summary": f"Synthesized decision: {decision_category}.",
        "decision_category": decision_category,
    })

    # Step 6: Heuristic Confidence & Uncertainty
    confidence = compute_heuristic_confidence(
        evidence_records=evidence_records,
        conflicts=conflicts,
        missing_items=missing_items,
        rules_evaluated=rules_evaluated,
        custom_weights=confidence_weights,
    )
    reasoning_trace.append({
        "stage": "confidence_assessment",
        "summary": f"Heuristic confidence: {confidence['overall_score']}/100 ({confidence['confidence_category']}).",
    })

    predicted_outcome = {
        "expected_outcome": "positive" if decision_category == "APPROVE" else ("negative" if decision_category == "REJECT" else "uncertain"),
        "heuristic_confidence": confidence["overall_score"],
        "score_type": "heuristic",
    }

    return {
        "decision_category": decision_category,
        "explanation": explanation,
        "conflicts": conflicts,
        "missing_information": missing_items,
        "rules_triggered": rules_evaluated,
        "reasoning_trace": reasoning_trace,
        "confidence": confidence,
        "predicted_outcome": predicted_outcome,
    }
