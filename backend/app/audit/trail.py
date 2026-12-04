import hashlib
import io
import json
from typing import Any
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session
from app.models.audit_feedback import AuditEvent

GENESIS_HASH = "0" * 64


def compute_event_hash(previous_hash: str, event_type: str, sequence_number: int, payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        {
            "previous_hash": previous_hash,
            "event_type": event_type,
            "sequence_number": sequence_number,
            "payload": payload,
        },
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def append_audit_event(
    db: Session,
    organization_id: str,
    decision_id: str,
    actor_id: str | None,
    event_type: str,
    payload: dict[str, Any],
) -> AuditEvent:
    last_event = (
        db.query(AuditEvent)
        .filter(AuditEvent.decision_id == decision_id)
        .order_by(AuditEvent.sequence_number.desc())
        .first()
    )
    prev_hash = last_event.event_hash if last_event else GENESIS_HASH
    seq = (last_event.sequence_number + 1) if last_event else 1
    ev_hash = compute_event_hash(prev_hash, event_type, seq, payload)

    event = AuditEvent(
        organization_id=organization_id,
        decision_id=decision_id,
        actor_id=actor_id,
        sequence_number=seq,
        event_type=event_type,
        payload=payload,
        previous_hash=prev_hash,
        event_hash=ev_hash,
    )
    db.add(event)
    return event


def verify_audit_chain(events: list[AuditEvent]) -> dict[str, Any]:
    ordered = sorted(events, key=lambda e: e.sequence_number)
    expected_prev = GENESIS_HASH
    tampered_events: list[dict[str, Any]] = []

    for ev in ordered:
        if ev.previous_hash != expected_prev:
            tampered_events.append(
                {
                    "event_id": ev.id,
                    "sequence_number": ev.sequence_number,
                    "reason": "previous_hash mismatch (broken chain link)",
                }
            )
        recomputed = compute_event_hash(ev.previous_hash, ev.event_type, ev.sequence_number, ev.payload)
        if recomputed != ev.event_hash:
            tampered_events.append(
                {
                    "event_id": ev.id,
                    "sequence_number": ev.sequence_number,
                    "reason": "event_hash mismatch (payload or metadata modified)",
                }
            )
        expected_prev = ev.event_hash

    return {
        "valid": len(tampered_events) == 0,
        "checked_events": len(ordered),
        "tampered_events": tampered_events,
        "note": (
            "SHA-256 hash chain verified intact. Note: hash chaining provides tamper-evidence, "
            "not absolute tamper-proofing against privileged database-level rewrites."
        ),
    }


def export_audit_pdf(audit_record: dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50

    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, y, "TrustChain AI — Verifiable Decision Audit Report")
    y -= 24

    p.setFont("Helvetica", 10)
    lines = [
        f"Decision ID: {audit_record.get('decision_id')}",
        f"Timestamp: {audit_record.get('timestamp')}",
        f"Domain: {audit_record.get('domain')}",
        f"Decision: {audit_record.get('decision')}",
        f"Engine Version: {audit_record.get('engine_version')}",
        f"Confidence Score: {audit_record.get('confidence', {}).get('score')} ({audit_record.get('confidence', {}).get('type')})",
        f"Explanation: {audit_record.get('decision_explanation')}",
        f"Evidence Items: {len(audit_record.get('evidence', []))}",
        f"Conflicts Detected: {len(audit_record.get('conflicts', []))}",
        f"Missing Fields: {len(audit_record.get('missing_information', []))}",
        f"Audit Events Count: {len(audit_record.get('audit_events', []))}",
    ]
    for line in lines:
        if y < 60:
            p.showPage()
            y = height - 50
            p.setFont("Helvetica", 10)
        p.drawString(50, y, line[:100])
        y -= 16

    p.showPage()
    p.save()
    return buffer.getvalue()
