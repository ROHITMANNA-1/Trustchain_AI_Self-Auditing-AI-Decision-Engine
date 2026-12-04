import os
os.environ["DATABASE_URL"] = "sqlite:///./test_trustchain.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-pytest-only-32-chars"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database.base import Base
from app.database.session import get_db
from app.models.audit_feedback import AuditEvent

TEST_DB_URL = "sqlite:///./test_trustchain.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()
    if os.path.exists("./test_trustchain.db"):
        os.remove("./test_trustchain.db")


client = TestClient(app)


def _register_and_login(email: str = "analyst@trustchain.ai", role: str = "ANALYST") -> str:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Test Analyst",
            "password": "StrongPassword123!",
            "organization_name": "TrustChain Test Org",
            "role": role,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


def test_health_and_unauthorized_blocked():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"

    unauth = client.get("/api/v1/decisions")
    assert unauth.status_code == 401


def test_valid_decision_and_provenance():
    token = _register_and_login("user1@trustchain.ai")
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": "Clean Financial Assessment",
        "domain": "financial_risk",
        "evidence": [
            {
                "attribute_key": "monthly_income",
                "value": 85000,
                "value_type": "numeric",
                "evidence_content": "Verified bank statement showing ₹85,000/month",
                "source_name": "HDFC Bank Statement",
                "source_type": "independently_verified",
                "verification_status": "VERIFIED",
                "reliability_score": 95.0,
            },
            {
                "attribute_key": "employment_status",
                "value": "verified",
                "value_type": "status",
                "evidence_content": "Payroll confirmation active",
                "source_name": "Employer HR API",
                "source_type": "external_api",
                "verification_status": "VERIFIED",
                "reliability_score": 90.0,
            },
            {
                "attribute_key": "credit_score",
                "value": 760,
                "value_type": "numeric",
                "evidence_content": "Bureau score 760",
                "source_name": "Credit Bureau",
                "source_type": "external_api",
                "verification_status": "VERIFIED",
                "reliability_score": 92.0,
            },
            {
                "attribute_key": "debt_to_income_ratio",
                "value": 0.25,
                "value_type": "numeric",
                "evidence_content": "DTI 25%",
                "source_name": "Liability Schedule",
                "source_type": "system_generated",
                "verification_status": "VERIFIED",
                "reliability_score": 85.0,
            },
        ],
    }
    resp = client.post("/api/v1/decisions", json=payload, headers=headers)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["decision_category"] == "APPROVE"
    assert data["confidence"]["overall_score"] >= 80
    assert data["confidence"]["score_type"] == "heuristic"
    assert len(data["conflicts"]) == 0
    assert len(data["missing_information"]) == 0


def test_contradictory_evidence_80k_vs_45k_and_counterfactual():
    token = _register_and_login("user2@trustchain.ai")
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": "Hackathon Demo — Conflicting Income Case",
        "domain": "financial_risk",
        "evidence": [
            {
                "attribute_key": "monthly_income",
                "value": 80000,
                "value_type": "numeric",
                "evidence_content": "Applicant declared monthly income = ₹80,000",
                "source_name": "Self-Declared Application",
                "source_type": "user_provided",
                "verification_status": "UNVERIFIED",
                "reliability_score": 45.0,
            },
            {
                "attribute_key": "monthly_income",
                "value": 45000,
                "value_type": "numeric",
                "evidence_content": "Uploaded payslip shows monthly income = ₹45,000",
                "source_name": "Uploaded Payslip PDF",
                "source_type": "uploaded_document",
                "verification_status": "UNVERIFIED",
                "reliability_score": 55.0,
            },
            {
                "attribute_key": "employment_status",
                "value": "active",
                "value_type": "status",
                "evidence_content": "Employment active",
                "source_name": "Application Form",
                "source_type": "user_provided",
                "verification_status": "UNVERIFIED",
                "reliability_score": 45.0,
            },
        ],
    }
    resp = client.post("/api/v1/decisions", json=payload, headers=headers)
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["decision_category"] == "REVIEW"
    assert len(data["conflicts"]) == 1
    assert data["conflicts"][0]["severity"] == "CRITICAL"

    dec_id = data["id"]

    # Graph endpoint
    graph_resp = client.get(f"/api/v1/decisions/{dec_id}/graph", headers=headers)
    assert graph_resp.status_code == 200
    assert graph_resp.json()["stats"]["node_count"] >= 4

    # Audit & integrity check
    audit_resp = client.get(f"/api/v1/decisions/{dec_id}/audit", headers=headers)
    assert audit_resp.status_code == 200
    assert audit_resp.json()["integrity_verification"]["valid"] is True

    # PDF export
    pdf_resp = client.get(f"/api/v1/decisions/{dec_id}/audit/export?format=pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"

    # Counterfactual resolving conflict
    cf_resp = client.post(
        "/api/v1/counterfactuals",
        json={"decision_id": dec_id, "resolve_conflicts": True, "verify_all_sources": True},
        headers=headers,
    )
    assert cf_resp.status_code == 200
    assert cf_resp.json()["is_hypothetical"] is True
    assert cf_resp.json()["counterfactual"]["decision_category"] == "APPROVE"

    # Outcome feedback & error attribution
    fb_resp = client.post(
        f"/api/v1/decisions/{dec_id}/feedback",
        json={"observed_outcome": "defaulted", "notes": "Actual repayment failed"},
        headers=headers,
    )
    assert fb_resp.status_code == 200
    assert len(fb_resp.json()["error_attributions"]) >= 1

    # Calibration minimum sample guard
    cal_resp = client.get("/api/v1/analytics/calibration", headers=headers)
    assert cal_resp.status_code == 200
    assert cal_resp.json()["sufficient_samples"] is False


def test_missing_mandatory_evidence_and_tamper_detection():
    token = _register_and_login("user3@trustchain.ai")
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post(
        "/api/v1/decisions",
        json={"title": "Incomplete Claim", "domain": "insurance_claims", "evidence": []},
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["decision_category"] == "INSUFFICIENT_EVIDENCE"
    assert len(data["missing_information"]) >= 3

    # Simulate tampering in DB and verify detection
    db = TestingSessionLocal()
    try:
        ev = db.query(AuditEvent).filter(AuditEvent.decision_id == data["id"]).first()
        ev.payload = {"tampered": True}
        db.commit()
    finally:
        db.close()

    verify_resp = client.post("/api/v1/audit/verify", json={"decision_id": data["id"]}, headers=headers)
    assert verify_resp.status_code == 200
    assert verify_resp.json()["valid"] is False
    assert len(verify_resp.json()["tampered_events"]) >= 1


def test_invalid_upload_rejected():
    token = _register_and_login("user4@trustchain.ai")
    headers = {"Authorization": f"Bearer {token}"}
    resp = client.post(
        "/api/v1/datasets/upload",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        headers=headers,
    )
    assert resp.status_code == 400
