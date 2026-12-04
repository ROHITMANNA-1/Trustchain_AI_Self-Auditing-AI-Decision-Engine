from typing import Any

DOMAIN_REQUIREMENTS: dict[str, list[dict[str, str]]] = {
    "financial_risk": [
        {
            "field_name": "monthly_income",
            "importance": "MANDATORY",
            "expected_evidence": "Verified payslip, bank statement, or tax filing",
            "reason": "Core repayment capacity indicator required for financial risk evaluation.",
            "decision_impact": "Blocks APPROVE/REJECT and triggers INSUFFICIENT_EVIDENCE.",
        },
        {
            "field_name": "employment_status",
            "importance": "MANDATORY",
            "expected_evidence": "Employment verification letter or payroll record",
            "reason": "Income stability assessment requires employment confirmation.",
            "decision_impact": "Blocks automated approval until employment is documented.",
        },
        {
            "field_name": "credit_score",
            "importance": "RECOMMENDED",
            "expected_evidence": "Credit bureau report",
            "reason": "Provides historical creditworthiness signal.",
            "decision_impact": "Reduces completeness and confidence score when absent.",
        },
        {
            "field_name": "debt_to_income_ratio",
            "importance": "RECOMMENDED",
            "expected_evidence": "Existing liability schedule",
            "reason": "Measures existing debt burden relative to income.",
            "decision_impact": "Reduces completeness score if omitted.",
        },
    ],
    "insurance_claims": [
        {
            "field_name": "policy_number",
            "importance": "MANDATORY",
            "expected_evidence": "Active insurance policy schedule",
            "reason": "Must confirm coverage exists on incident date.",
            "decision_impact": "Blocks claim adjudication and triggers INSUFFICIENT_EVIDENCE.",
        },
        {
            "field_name": "incident_date",
            "importance": "MANDATORY",
            "expected_evidence": "Incident report or official log",
            "reason": "Required to verify claim falls within policy coverage period.",
            "decision_impact": "Blocks claim approval without verified incident date.",
        },
        {
            "field_name": "claim_amount",
            "importance": "MANDATORY",
            "expected_evidence": "Itemized repair invoice or medical bill",
            "reason": "Required to evaluate claim valuation and policy limits.",
            "decision_impact": "Cannot adjudicate payout without claimed amount.",
        },
        {
            "field_name": "supporting_report",
            "importance": "RECOMMENDED",
            "expected_evidence": "Police report, adjuster inspection, or medical summary",
            "reason": "Corroborates incident occurrence and severity.",
            "decision_impact": "Lowers completeness and increases manual review likelihood.",
        },
    ],
    "enterprise_decision": [
        {
            "field_name": "business_justification",
            "importance": "MANDATORY",
            "expected_evidence": "Proposal or business case document",
            "reason": "Establishes decision objective and expected value.",
            "decision_impact": "Triggers INSUFFICIENT_EVIDENCE if absent.",
        },
        {
            "field_name": "risk_owner",
            "importance": "MANDATORY",
            "expected_evidence": "Assigned accountable stakeholder",
            "reason": "Governance requires clear accountability.",
            "decision_impact": "Blocks approval without an identified owner.",
        },
        {
            "field_name": "budget_impact",
            "importance": "RECOMMENDED",
            "expected_evidence": "Financial impact estimate",
            "reason": "Quantifies resource commitment.",
            "decision_impact": "Reduces completeness score when missing.",
        },
    ],
}


def detect_missing_information(
    domain: str,
    evidence_records: list[dict[str, Any]],
    custom_mandatory: list[str] | None = None,
) -> list[dict[str, Any]]:
    present_keys = {ev["attribute_key"].lower() for ev in evidence_records}
    requirements = list(DOMAIN_REQUIREMENTS.get(domain, DOMAIN_REQUIREMENTS["enterprise_decision"]))

    if custom_mandatory:
        existing = {r["field_name"] for r in requirements}
        for field in custom_mandatory:
            if field not in existing:
                requirements.append(
                    {
                        "field_name": field,
                        "importance": "MANDATORY",
                        "expected_evidence": f"Verified record for '{field}'",
                        "reason": "Required by active custom policy configuration.",
                        "decision_impact": "Blocks automated decisioning until supplied.",
                    }
                )

    missing = []
    for req in requirements:
        if req["field_name"].lower() not in present_keys:
            missing.append(
                {
                    "field_name": req["field_name"],
                    "importance": req["importance"],
                    "reason": req["reason"],
                    "expected_evidence": req["expected_evidence"],
                    "decision_impact": req["decision_impact"],
                    "resolution_status": "MISSING",
                }
            )
    return missing
