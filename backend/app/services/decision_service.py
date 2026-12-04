import uuid
from typing import Any
from sqlalchemy.orm import Session
from app.models.decision import Decision, ConfidenceAssessment
from app.models.evidence import (
    EvidenceSource,
    Evidence,
    EvidenceConflict,
    MissingInformation,
    EvidenceRelationship,
)
from app.models.policy import Policy, PolicyVersion
from app.conflict_detection.detector import normalize_evidence_value
from app.provenance.tracker import build_provenance_record
from app.decision_engine.engine import DEFAULT_DOMAIN_POLICIES, run_decision_pipeline
from app.audit.trail import append_audit_event


def ensure_default_policy(db: Session, domain: str) -> PolicyVersion:
    default_cfg = DEFAULT_DOMAIN_POLICIES.get(domain, DEFAULT_DOMAIN_POLICIES["enterprise_decision"])
    policy = db.query(Policy).filter(Policy.code == default_cfg["code"], Policy.organization_id.is_(None)).first()
    if not policy:
        policy = Policy(
            organization_id=None,
            code=default_cfg["code"],
            name=default_cfg["name"],
            domain=domain,
            description=f"Standard baseline governance policy for {domain}",
            is_active=True,
        )
        db.add(policy)
        db.flush()

    pv = (
        db.query(PolicyVersion)
        .filter(PolicyVersion.policy_id == policy.id, PolicyVersion.version == default_cfg["version"])
        .first()
    )
    if not pv:
        pv = PolicyVersion(
            policy_id=policy.id,
            version=default_cfg["version"],
            rules=default_cfg["rules"],
            mandatory_fields=default_cfg["mandatory_fields"],
            severity="mandatory",
            default_action="REVIEW",
            is_active=True,
        )
        db.add(pv)
        db.flush()
    return pv


def create_and_evaluate_decision(
    db: Session,
    organization_id: str,
    user_id: str | None,
    title: str,
    domain: str,
    input_summary: dict[str, Any],
    evidence_inputs: list[dict[str, Any]],
    policy_version_id: str | None = None,
    confidence_weights: dict[str, float] | None = None,
) -> Decision:
    pv = None
    if policy_version_id:
        pv = db.query(PolicyVersion).filter(PolicyVersion.id == policy_version_id).first()
    if not pv:
        pv = ensure_default_policy(db, domain)

    policy_config = {
        "name": pv.policy.name if pv.policy else domain,
        "version": pv.version,
        "rules": pv.rules,
        "mandatory_fields": pv.mandatory_fields,
    }

    prepared_evidence: list[dict[str, Any]] = []
    source_cache: dict[tuple[str, str], EvidenceSource] = {}

    for item in evidence_inputs:
        ev_id = str(uuid.uuid4())
        norm_val = normalize_evidence_value(item["value"], item.get("value_type", "string"))
        prov = build_provenance_record(
            source_name=item["source_name"],
            source_type=item["source_type"],
            source_reference=item.get("source_reference", "manual_entry"),
            verification_status=item.get("verification_status", "UNVERIFIED"),
            raw_value=item["value"],
            normalized_value=norm_val,
            extra_metadata=item.get("provenance_metadata"),
        )
        eff_rel = item.get("reliability_score") or prov["effective_reliability"]

        src_key = (item["source_name"], item["source_type"])
        if src_key not in source_cache:
            src = EvidenceSource(
                organization_id=organization_id,
                source_name=item["source_name"],
                source_type=item["source_type"],
                source_reference=item.get("source_reference", "manual_entry"),
                reliability_score=eff_rel,
                is_verified=item.get("verification_status") == "VERIFIED",
                lineage_metadata=prov,
            )
            db.add(src)
            db.flush()
            source_cache[src_key] = src

        prepared_evidence.append(
            {
                "id": ev_id,
                "source_obj": source_cache[src_key],
                "attribute_key": item["attribute_key"],
                "value": item["value"],
                "normalized_value": norm_val,
                "value_type": item.get("value_type", "string"),
                "evidence_content": item["evidence_content"],
                "extracted_fact": {"attribute": item["attribute_key"], "value": item["value"], "normalized": norm_val},
                "evidence_category": item.get("evidence_category", "general"),
                "reliability_score": eff_rel,
                "verification_status": item.get("verification_status", "UNVERIFIED"),
                "provenance_metadata": prov,
                "source_name": item["source_name"],
            }
        )

    result = run_decision_pipeline(
        domain=domain,
        evidence_records=prepared_evidence,
        policy_config=policy_config,
        confidence_weights=confidence_weights,
    )

    decision = Decision(
        organization_id=organization_id,
        created_by=user_id,
        title=title,
        domain=domain,
        decision_category=result["decision_category"],
        engine_version="1.0.0",
        policy_version_id=pv.id,
        input_summary=input_summary,
        rules_triggered=result["rules_triggered"],
        reasoning_trace=result["reasoning_trace"],
        predicted_outcome=result["predicted_outcome"],
        explanation=result["explanation"],
        status="EVALUATED",
    )
    db.add(decision)
    db.flush()

    for ev in prepared_evidence:
        ev_row = Evidence(
            id=ev["id"],
            decision_id=decision.id,
            source_id=ev["source_obj"].id,
            attribute_key=ev["attribute_key"],
            evidence_content=ev["evidence_content"],
            extracted_fact=ev["extracted_fact"],
            normalized_value=ev["normalized_value"],
            value_type=ev["value_type"],
            evidence_category=ev["evidence_category"],
            reliability_score=ev["reliability_score"],
            verification_status=ev["verification_status"],
            supporting_or_conflicting=ev.get("supporting_or_conflicting", "SUPPORTING"),
            provenance_metadata=ev["provenance_metadata"],
        )
        db.add(ev_row)

        db.add(
            EvidenceRelationship(
                decision_id=decision.id,
                from_node_id=ev["id"],
                from_node_type="Evidence",
                to_node_id=decision.id,
                to_node_type="Decision",
                relationship_type="CONTRADICTS" if ev.get("supporting_or_conflicting") == "CONFLICTING" else "SUPPORTS",
            )
        )

    db.flush()

    for c in result["conflicts"]:
        db.add(
            EvidenceConflict(
                decision_id=decision.id,
                evidence_a_id=c["evidence_a_id"],
                evidence_b_id=c["evidence_b_id"],
                attribute_key=c["attribute_key"],
                conflict_type=c["conflict_type"],
                severity=c["severity"],
                severity_score=c["severity_score"],
                explanation=c["explanation"],
                decision_impact=c["decision_impact"],
            )
        )

    for m in result["missing_information"]:
        db.add(
            MissingInformation(
                decision_id=decision.id,
                field_name=m["field_name"],
                importance=m["importance"],
                reason=m["reason"],
                expected_evidence=m["expected_evidence"],
                decision_impact=m["decision_impact"],
                resolution_status=m["resolution_status"],
            )
        )

    conf = result["confidence"]
    db.add(
        ConfidenceAssessment(
            decision_id=decision.id,
            overall_score=conf["overall_score"],
            confidence_category=conf["confidence_category"],
            score_type=conf["score_type"],
            evidence_quality=conf["evidence_quality"],
            source_reliability=conf["source_reliability"],
            completeness=conf["completeness"],
            consistency=conf["consistency"],
            policy_coverage=conf["policy_coverage"],
            model_reliability=conf["model_reliability"],
            weights_used=conf["weights_used"],
            positive_contributors=conf["positive_contributors"],
            negative_contributors=conf["negative_contributors"],
            uncertainty_factors=conf["uncertainty_factors"],
            limitations=conf["limitations"],
        )
    )

    append_audit_event(
        db=db,
        organization_id=organization_id,
        decision_id=decision.id,
        actor_id=user_id,
        event_type="DECISION_EVALUATED",
        payload={
            "decision_category": result["decision_category"],
            "domain": domain,
            "policy_version_id": pv.id,
            "confidence_score": conf["overall_score"],
            "evidence_count": len(prepared_evidence),
            "conflict_count": len(result["conflicts"]),
            "missing_count": len(result["missing_information"]),
        },
    )

    db.commit()
    db.refresh(decision)
    return decision
