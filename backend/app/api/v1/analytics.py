import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import get_settings
from app.database.session import get_db
from app.models.auth import User
from app.models.decision import Decision, ConfidenceAssessment
from app.models.evidence import EvidenceConflict, MissingInformation
from app.models.audit_feedback import OutcomeFeedback, ErrorAttribution, DatasetRegistry, UploadedFile
from app.security.auth import get_current_user, get_user_org_membership, require_roles
from app.confidence.scorer import compute_calibration_metrics
from app.evidence_engine.ingestion import compute_sha256, parse_uploaded_file

router = APIRouter(tags=["Analytics & Datasets"])
settings = get_settings()


@router.get("/analytics/overview")
def analytics_overview(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    org_id = membership.organization_id

    decisions = db.query(Decision).filter(Decision.organization_id == org_id).all()
    decision_ids = [d.id for d in decisions]

    total = len(decisions)
    pending_reviews = sum(1 for d in decisions if d.decision_category in {"REVIEW", "INSUFFICIENT_EVIDENCE"} and d.status != "REVIEWED")

    dist: dict[str, int] = {"APPROVE": 0, "REJECT": 0, "REVIEW": 0, "INSUFFICIENT_EVIDENCE": 0}
    domain_dist: dict[str, int] = {}
    for d in decisions:
        dist[d.decision_category] = dist.get(d.decision_category, 0) + 1
        domain_dist[d.domain] = domain_dist.get(d.domain, 0) + 1

    conf_scores = [d.confidence_assessment.overall_score for d in decisions if d.confidence_assessment]
    avg_confidence = round(sum(conf_scores) / len(conf_scores), 2) if conf_scores else None

    conflicts_count = (
        db.query(EvidenceConflict).filter(EvidenceConflict.decision_id.in_(decision_ids)).count()
        if decision_ids
        else 0
    )
    missing_cases = (
        db.query(MissingInformation.decision_id)
        .filter(MissingInformation.decision_id.in_(decision_ids))
        .distinct()
        .count()
        if decision_ids
        else 0
    )
    feedbacks = (
        db.query(OutcomeFeedback).filter(OutcomeFeedback.decision_id.in_(decision_ids)).all()
        if decision_ids
        else []
    )
    evaluated_fb = [f for f in feedbacks if f.prediction_correct is not None]
    accuracy = (
        round(sum(1 for f in evaluated_fb if f.prediction_correct) / len(evaluated_fb), 4)
        if len(evaluated_fb) >= 5
        else None
    )

    return {
        "total_decisions": total,
        "pending_reviews": pending_reviews,
        "average_heuristic_confidence": avg_confidence,
        "conflicts_detected": conflicts_count,
        "missing_evidence_cases": missing_cases,
        "feedback_records": len(feedbacks),
        "observed_accuracy": accuracy,
        "accuracy_note": (
            "Computed from observed outcomes." if accuracy is not None else "Insufficient evaluated outcomes (min 5 required)."
        ),
        "decision_distribution": dist,
        "domain_distribution": domain_dist,
        "recent_decisions": [
            {
                "id": d.id,
                "title": d.title,
                "domain": d.domain,
                "decision_category": d.decision_category,
                "confidence_score": d.confidence_assessment.overall_score if d.confidence_assessment else None,
                "created_at": d.created_at.isoformat(),
            }
            for d in sorted(decisions, key=lambda x: x.created_at, reverse=True)[:5]
        ],
    }


@router.get("/analytics/calibration")
def analytics_calibration(
    domain: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    q = db.query(Decision).filter(Decision.organization_id == membership.organization_id)
    if domain:
        q = q.filter(Decision.domain == domain)
    decisions = q.all()

    confs = []
    outcomes = []
    for d in decisions:
        if not d.confidence_assessment or not d.feedbacks:
            continue
        for fb in d.feedbacks:
            if fb.prediction_correct is not None:
                confs.append(d.confidence_assessment.overall_score / 100.0)
                outcomes.append(1 if fb.prediction_correct else 0)

    return compute_calibration_metrics(confs, outcomes)


@router.get("/analytics/error-attribution")
def analytics_error_attribution(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    decision_ids = [
        d.id for d in db.query(Decision.id).filter(Decision.organization_id == membership.organization_id).all()
    ]
    if not decision_ids:
        return {"total_attributions": 0, "by_category": {}, "recent": []}

    attrs = db.query(ErrorAttribution).filter(ErrorAttribution.decision_id.in_(decision_ids)).all()
    by_cat: dict[str, int] = {}
    for a in attrs:
        by_cat[a.attribution_category] = by_cat.get(a.attribution_category, 0) + 1

    return {
        "total_attributions": len(attrs),
        "by_category": by_cat,
        "recent": [
            {
                "id": a.id,
                "decision_id": a.decision_id,
                "category": a.attribution_category,
                "confidence_level": a.confidence_level,
                "description": a.description,
                "signals": a.supporting_signals,
            }
            for a in attrs[-20:]
        ],
    }


@router.get("/datasets")
def list_datasets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    datasets = (
        db.query(DatasetRegistry)
        .filter(
            (DatasetRegistry.organization_id == membership.organization_id)
            | (DatasetRegistry.organization_id.is_(None))
        )
        .order_by(DatasetRegistry.created_at.desc())
        .all()
    )
    return [
        {
            "id": ds.id,
            "name": ds.name,
            "provider": ds.provider,
            "source_url": ds.source_url,
            "license_name": ds.license_name,
            "data_provenance_type": ds.data_provenance_type,
            "version": ds.version,
            "record_count": ds.record_count,
            "field_count": ds.field_count,
            "intended_purpose": ds.intended_purpose,
            "limitations": ds.limitations,
            "quality_report": ds.quality_report,
            "retrieval_date": ds.retrieval_date.isoformat(),
        }
        for ds in datasets
    ]


@router.post("/datasets/upload")
async def upload_file_or_dataset(
    file: UploadFile = File(...),
    register_as_dataset: bool = Form(False),
    dataset_name: str = Form("Uploaded Evidence File"),
    provider: str = Form("User Upload"),
    license_name: str = Form("Proprietary / Internal"),
    data_provenance_type: str = Form("original_real_world"),
    current_user: User = Depends(require_roles(["ADMIN", "ANALYST", "REVIEWER"])),
    db: Session = Depends(get_db),
):
    membership = get_user_org_membership(db, current_user)
    filename = file.filename or "upload.bin"
    ext = Path(filename).suffix.lower()
    if ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"File type '{ext}' not allowed. Allowed: {settings.allowed_extensions_list}",
        )

    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=413, detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB} MB limit")
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    checksum = compute_sha256(content)
    try:
        parsed = parse_uploaded_file(filename, content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {exc}") from exc

    upload_dir = Path(settings.UPLOAD_DIR) / membership.organization_id
    upload_dir.mkdir(parents=True, exist_ok=True)
    safe_name = f"{uuid.uuid4()}{ext}"
    stored_path = upload_dir / safe_name
    stored_path.write_bytes(content)

    uf = UploadedFile(
        organization_id=membership.organization_id,
        uploaded_by=current_user.id,
        original_filename=os.path.basename(filename),
        stored_path=str(stored_path),
        content_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content),
        sha256_checksum=checksum,
        extraction_summary={
            "file_type": parsed["file_type"],
            "row_count": parsed["row_count"],
            "columns": parsed["columns"],
            "duplicate_rows": parsed["duplicate_rows"],
        },
    )
    db.add(uf)

    dataset_id = None
    if register_as_dataset:
        ds = DatasetRegistry(
            organization_id=membership.organization_id,
            name=dataset_name,
            provider=provider,
            source_url="uploaded://local",
            license_name=license_name,
            data_provenance_type=data_provenance_type,
            record_count=parsed["row_count"],
            field_count=len(parsed["columns"]),
            intended_purpose="Evidence ingestion and decision validation",
            limitations="User-uploaded file; verify source provenance before production reliance.",
            quality_report={
                "duplicate_rows": parsed["duplicate_rows"],
                "missing_values": parsed["missing_values"],
                "columns": parsed["columns"],
            },
        )
        db.add(ds)
        db.flush()
        dataset_id = ds.id

    db.commit()
    return {
        "file_id": uf.id,
        "dataset_id": dataset_id,
        "filename": uf.original_filename,
        "sha256_checksum": checksum,
        "parsed": parsed,
    }
