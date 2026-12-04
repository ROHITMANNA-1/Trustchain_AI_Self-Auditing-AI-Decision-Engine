import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.auth import User
from app.models.decision import Decision
from app.models.audit_feedback import AuditEvent, OutcomeFeedback, ErrorAttribution, HumanReview
from app.schemas.decision import (
    DecisionCreateRequest,
    DecisionSummaryOut,
    DecisionDetailOut,
    EvidenceOut,
    ConflictOut,
    MissingInfoOut,
    ConfidenceOut,
    FeedbackRequest,
    ReviewRequest,
    CounterfactualRequest,
    PolicySimulateRequest,
    AuditVerifyRequest,
)
from app.security.auth import get_current_user, get_user_org_membership, require_roles
from app.services.decision_service import create_and_evaluate_decision
from app.graph.builder import build_decision_graph
from app.audit.trail import append_audit_event, verify_audit_chain, export_audit_pdf
from app.feedback.attribution import evaluate_outcome_and_attribute
from app.conflict_detection.detector import normalize_evidence_value
from app.decision_engine.engine import run_decision_pipeline

router = APIRouter(tags=["Decisions & Governance"])


def _get_org_decision(db: Session, decision_id: str, org_id: str) -> Decision:
    decision = (
        db.query(Decision)
        .filter(Decision.id == decision_id, Decision.organization_id == org_id)
        .first()
    )
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    return decision


def _serialize_evidence(ev) -> EvidenceOut:
    return EvidenceOut(
        id=ev.id,
        decision_id=ev.decision_id,
        source_id=ev.source_id,
        source_name=ev.source.source_name if ev.source else None,
        source_type=ev.source.source_type if ev.source else None,
        source_reference=ev.source.source_reference if ev.source else None,
        attribute_key=ev.attribute_key,
        evidence_content=ev.evidence_content,
        extracted_fact=ev.extracted_fact,
        normalized_value=ev.normalized_value,
        value_type=ev.value_type,
        evidence_category=ev.evidence_category,
        reliability_score=ev.reliability_score,
        collection_timestamp=ev.collection_timestamp,
        verification_status=ev.verification_status,
        supporting_or_conflicting=ev.supporting_or_conflicting,
        provenance_metadata=ev.provenance_metadata,
    )


def _build_audit_record(decision: Decision) -> dict:
    conf = decision.confidence_assessment
    return {
        "decision_id": decision.id,
        "timestamp": decision.created_at.isoformat(),
        "domain": decision.domain,
        "engine_version": decision.engine_version,
        "policy_version": decision.policy_version_id,
        "input_summary": decision.input_summary,
        "evidence": [
            {
                "evidence_id": ev.id,
                "attribute_key": ev.attribute_key,
                "normalized_value": ev.normalized_value,
                "source_name": ev.source.source_name if ev.source else None,
                "source_type": ev.source.source_type if ev.source else None,
                "verification_status": ev.verification_status,
                "reliability_score": ev.reliability_score,
                "supporting_or_conflicting": ev.supporting_or_conflicting,
            }
            for ev in decision.evidence_items
        ],
        "provenance": [ev.provenance_metadata for ev in decision.evidence_items],
        "conflicts": [
            {
                "id": c.id,
                "attribute_key": c.attribute_key,
                "severity": c.severity,
                "explanation": c.explanation,
                "decision_impact": c.decision_impact,
            }
            for c in decision.conflicts
        ],
        "missing_information": [
            {
                "field_name": m.field_name,
                "importance": m.importance,
                "reason": m.reason,
                "decision_impact": m.decision_impact,
            }
            for m in decision.missing_items
        ],
        "policy_evaluations": decision.rules_triggered,
        "confidence": {
            "score": conf.overall_score if conf else 0,
            "type": conf.score_type if conf else "heuristic",
            "category": conf.confidence_category if conf else "Insufficient",
            "contributing_factors": (conf.positive_contributors + conf.negative_contributors) if conf else [],
            "uncertainty": conf.uncertainty_factors if conf else [],
        },
        "reasoning_trace": decision.reasoning_trace,
        "decision": decision.decision_category,
        "decision_explanation": decision.explanation,
        "predicted_outcome": decision.predicted_outcome,
        "actual_outcome": [
            {"observed_outcome": fb.observed_outcome, "prediction_correct": fb.prediction_correct}
            for fb in decision.feedbacks
        ]
        or None,
        "audit_events": [
            {
                "sequence_number": ae.sequence_number,
                "event_type": ae.event_type,
                "previous_hash": ae.previous_hash,
                "event_hash": ae.event_hash,
                "created_at": ae.created_at.isoformat(),
            }
            for ae in sorted(decision.audit_events, key=lambda x: x.sequence_number)
        ],
    }


@router.post("/decisions", response_model=DecisionDetailOut, status_code=status.HTTP_201_CREATED)
def create_decision(
    payload: DecisionCreateRequest,
    current_user: User = Depends(require_roles(["ADMIN", "ANALYST", "REVIEWER"])),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    decision = create_and_evaluate_decision(
        db=db,
        organization_id=membership.organization_id,
        user_id=current_user.id,
        title=payload.title,
        domain=payload.domain,
        input_summary=payload.input_summary,
        evidence_inputs=[ev.model_dump() for ev in payload.evidence],
        policy_version_id=payload.policy_version_id,
        confidence_weights=payload.confidence_weights,
    )
    return get_decision(decision.id, current_user=current_user, db=db)


@router.get("/decisions", response_model=list[DecisionSummaryOut])
def list_decisions(
    domain: str | None = None,
    category: str | None = None,
    search: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    q = db.query(Decision).filter(Decision.organization_id == membership.organization_id)
    if domain:
        q = q.filter(Decision.domain == domain)
    if category:
        q = q.filter(Decision.decision_category == category)
    if search:
        q = q.filter(Decision.title.ilike(f"%{search}%"))

    rows = q.order_by(Decision.created_at.desc()).offset(skip).limit(limit).all()
    return [
        DecisionSummaryOut(
            id=d.id,
            title=d.title,
            domain=d.domain,
            decision_category=d.decision_category,
            status=d.status,
            engine_version=d.engine_version,
            policy_version_id=d.policy_version_id,
            explanation=d.explanation,
            created_at=d.created_at,
            confidence_score=d.confidence_assessment.overall_score if d.confidence_assessment else None,
            confidence_category=d.confidence_assessment.confidence_category if d.confidence_assessment else None,
            conflict_count=len(d.conflicts),
            missing_count=len(d.missing_items),
        )
        for d in rows
    ]


@router.get("/decisions/{decision_id}", response_model=DecisionDetailOut)
def get_decision(
    decision_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    conf = d.confidence_assessment
    return DecisionDetailOut(
        id=d.id,
        organization_id=d.organization_id,
        title=d.title,
        domain=d.domain,
        decision_category=d.decision_category,
        engine_version=d.engine_version,
        policy_version_id=d.policy_version_id,
        input_summary=d.input_summary,
        rules_triggered=d.rules_triggered,
        reasoning_trace=d.reasoning_trace,
        predicted_outcome=d.predicted_outcome,
        explanation=d.explanation,
        status=d.status,
        created_at=d.created_at,
        confidence=ConfidenceOut.model_validate(conf) if conf else None,
        evidence=[_serialize_evidence(ev) for ev in d.evidence_items],
        conflicts=[ConflictOut.model_validate(c) for c in d.conflicts],
        missing_information=[MissingInfoOut.model_validate(m) for m in d.missing_items],
    )


@router.get("/decisions/{decision_id}/evidence")
def get_decision_evidence(
    decision_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    return {
        "decision_id": d.id,
        "evidence": [_serialize_evidence(ev) for ev in d.evidence_items],
        "conflicts": [ConflictOut.model_validate(c) for c in d.conflicts],
        "missing_information": [MissingInfoOut.model_validate(m) for m in d.missing_items],
    }


@router.get("/decisions/{decision_id}/graph")
def get_decision_graph(
    decision_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    return build_decision_graph(
        decision=d,
        evidence_items=d.evidence_items,
        conflicts=d.conflicts,
        missing_items=d.missing_items,
        feedbacks=d.feedbacks,
    )


@router.get("/decisions/{decision_id}/audit")
def get_decision_audit(
    decision_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    events = sorted(d.audit_events, key=lambda e: e.sequence_number)
    verification = verify_audit_chain(events)
    return {
        "audit_record": _build_audit_record(d),
        "integrity_verification": verification,
    }


@router.get("/decisions/{decision_id}/audit/export")
def export_decision_audit(
    decision_id: str,
    format: str = Query("json", pattern="^(json|pdf)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    record = _build_audit_record(d)
    if format == "pdf":
        pdf_bytes = export_audit_pdf(record)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="audit-{d.id}.pdf"'},
        )
    return record


@router.post("/decisions/{decision_id}/feedback")
def submit_feedback(
    decision_id: str,
    payload: FeedbackRequest,
    current_user: User = Depends(require_roles(["ADMIN", "ANALYST", "REVIEWER"])),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)

    eval_res = evaluate_outcome_and_attribute(
        decision_category=d.decision_category,
        observed_outcome=payload.observed_outcome,
        evidence_items=d.evidence_items,
        conflicts=d.conflicts,
        missing_items=d.missing_items,
    )

    fb = OutcomeFeedback(
        decision_id=d.id,
        recorded_by=current_user.id,
        observed_outcome=payload.observed_outcome,
        outcome_value=payload.outcome_value,
        prediction_correct=eval_res["prediction_correct"],
        prediction_error=eval_res["prediction_error"],
        notes=payload.notes,
    )
    db.add(fb)
    db.flush()

    created_attrs = []
    for attr in eval_res["attributions"]:
        ea = ErrorAttribution(
            feedback_id=fb.id,
            decision_id=d.id,
            attribution_category=attr["attribution_category"],
            confidence_level=attr["confidence_level"],
            description=attr["description"],
            supporting_signals=attr["supporting_signals"],
        )
        db.add(ea)
        created_attrs.append(attr)

    append_audit_event(
        db=db,
        organization_id=membership.organization_id,
        decision_id=d.id,
        actor_id=current_user.id,
        event_type="OUTCOME_FEEDBACK_RECORDED",
        payload={
            "feedback_id": fb.id,
            "observed_outcome": payload.observed_outcome,
            "prediction_correct": eval_res["prediction_correct"],
            "attributions_count": len(created_attrs),
        },
    )
    db.commit()
    return {
        "feedback_id": fb.id,
        "decision_id": d.id,
        "observed_outcome": fb.observed_outcome,
        "prediction_correct": fb.prediction_correct,
        "prediction_error": fb.prediction_error,
        "error_attributions": created_attrs,
    }


@router.post("/decisions/{decision_id}/review")
def submit_human_review(
    decision_id: str,
    payload: ReviewRequest,
    current_user: User = Depends(require_roles(["ADMIN", "REVIEWER"])),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, decision_id, membership.organization_id)
    review = HumanReview(
        decision_id=d.id,
        reviewer_id=current_user.id,
        review_action=payload.review_action,
        rationale=payload.rationale,
    )
    db.add(review)
    d.status = "REVIEWED"
    append_audit_event(
        db=db,
        organization_id=membership.organization_id,
        decision_id=d.id,
        actor_id=current_user.id,
        event_type="HUMAN_REVIEW_SUBMITTED",
        payload={"review_action": payload.review_action, "rationale": payload.rationale},
    )
    db.commit()
    return {"review_id": review.id, "decision_id": d.id, "status": d.status, "review_action": review.review_action}


@router.post("/counterfactuals")
def run_counterfactual(
    payload: CounterfactualRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    d = _get_org_decision(db, payload.decision_id, membership.organization_id)

    base_evidence = [
        {
            "id": ev.id,
            "attribute_key": ev.attribute_key,
            "value": ev.normalized_value,
            "normalized_value": ev.normalized_value,
            "value_type": ev.value_type,
            "evidence_content": ev.evidence_content,
            "reliability_score": 95.0 if payload.verify_all_sources else ev.reliability_score,
            "verification_status": "VERIFIED" if payload.verify_all_sources else ev.verification_status,
            "source_name": ev.source.source_name if ev.source else "Existing Source",
        }
        for ev in d.evidence_items
    ]

    if payload.resolve_conflicts:
        # Keep highest-reliability / verified item per attribute
        deduped: dict[str, dict] = {}
        for item in base_evidence:
            k = item["attribute_key"]
            if k not in deduped or item["reliability_score"] > deduped[k]["reliability_score"]:
                deduped[k] = item
        base_evidence = list(deduped.values())

    for mod in payload.modified_evidence:
        norm_val = normalize_evidence_value(mod.value, mod.value_type)
        # Replace matching attribute if resolving or append
        base_evidence = [e for e in base_evidence if e["attribute_key"] != mod.attribute_key]
        base_evidence.append(
            {
                "id": str(uuid.uuid4()),
                "attribute_key": mod.attribute_key,
                "value": mod.value,
                "normalized_value": norm_val,
                "value_type": mod.value_type,
                "evidence_content": mod.evidence_content,
                "reliability_score": mod.reliability_score,
                "verification_status": mod.verification_status,
                "source_name": mod.source_name,
            }
        )

    cf_result = run_decision_pipeline(
        domain=d.domain,
        evidence_records=base_evidence,
        policy_config=payload.policy_overrides,
    )
    return {
        "is_hypothetical": True,
        "disclaimer": "Counterfactual simulation only; original persisted decision is unchanged.",
        "original": {
            "decision_category": d.decision_category,
            "confidence_score": d.confidence_assessment.overall_score if d.confidence_assessment else 0,
            "explanation": d.explanation,
        },
        "counterfactual": cf_result,
    }


@router.post("/policies/simulate")
def simulate_policy(
    payload: PolicySimulateRequest,
    current_user: User = Depends(get_current_user),
):
    prepared = [
        {
            "id": str(uuid.uuid4()),
            "attribute_key": ev.attribute_key,
            "value": ev.value,
            "normalized_value": normalize_evidence_value(ev.value, ev.value_type),
            "value_type": ev.value_type,
            "evidence_content": ev.evidence_content,
            "reliability_score": ev.reliability_score,
            "verification_status": ev.verification_status,
            "source_name": ev.source_name,
        }
        for ev in payload.evidence
    ]
    result = run_decision_pipeline(
        domain=payload.domain,
        evidence_records=prepared,
        policy_config={
            "name": "Simulated Policy",
            "version": "sim-1.0",
            "rules": payload.custom_rules,
            "mandatory_fields": payload.mandatory_fields,
        },
    )
    return {"simulation": True, "result": result}


@router.post("/audit/verify")
def verify_audit(
    payload: AuditVerifyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    if payload.decision_id:
        d = _get_org_decision(db, payload.decision_id, membership.organization_id)
        return verify_audit_chain(d.audit_events)

    all_decisions = db.query(Decision).filter(Decision.organization_id == membership.organization_id).all()
    results = []
    overall_valid = True
    for d in all_decisions:
        res = verify_audit_chain(d.audit_events)
        if not res["valid"]:
            overall_valid = False
        results.append({"decision_id": d.id, **res})
    return {"valid": overall_valid, "decisions_checked": len(results), "details": results}
