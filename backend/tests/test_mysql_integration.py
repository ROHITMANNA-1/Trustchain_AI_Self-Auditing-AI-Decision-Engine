import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import get_settings
from app.database.session import engine
from app.main import app

settings = get_settings()
IS_MYSQL = settings.effective_database_url.startswith("mysql+pymysql")

EXPECTED_TABLES = {
    "users",
    "organizations",
    "organization_members",
    "decisions",
    "evidence",
    "evidence_sources",
    "evidence_relationships",
    "evidence_conflicts",
    "missing_information",
    "policies",
    "policy_versions",
    "confidence_assessments",
    "audit_events",
    "outcome_feedback",
    "error_attributions",
    "calibration_models",
    "dataset_registry",
    "human_reviews",
    "uploaded_files",
    "model_versions",
}


@pytest.mark.skipif(not IS_MYSQL, reason="Live MySQL DATABASE_URL not configured")
def test_mysql_tables_and_full_pipeline():
    with engine.connect() as conn:
        version = conn.execute(text("SELECT VERSION()")).scalar()
        assert version is not None
        rows = conn.execute(text("SHOW TABLES")).fetchall()
        table_names = {r[0] for r in rows}
        missing = EXPECTED_TABLES - table_names
        assert not missing, f"Missing MySQL tables: {missing}"

    # Ensure FastAPI uses the real MySQL get_db dependency
    app.dependency_overrides.clear()
    client = TestClient(app)

    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["database"] == "connected"

    unique_email = f"mysql_test_{uuid.uuid4().hex[:8]}@trustchain.ai"
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": unique_email,
            "full_name": "MySQL Integration Tester",
            "password": "StrongPassword123!",
            "organization_name": "MySQL Live Org",
        },
    )
    assert reg.status_code == 201, reg.text
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    dec = client.post(
        "/api/v1/decisions",
        json={
            "title": "MySQL Live Conflict Case",
            "domain": "financial_risk",
            "evidence": [
                {
                    "attribute_key": "monthly_income",
                    "value": 80000,
                    "value_type": "numeric",
                    "evidence_content": "Declared income ₹80,000",
                    "source_name": "Application",
                    "source_type": "user_provided",
                    "verification_status": "UNVERIFIED",
                },
                {
                    "attribute_key": "monthly_income",
                    "value": 45000,
                    "value_type": "numeric",
                    "evidence_content": "Payslip income ₹45,000",
                    "source_name": "Payslip PDF",
                    "source_type": "uploaded_document",
                    "verification_status": "UNVERIFIED",
                },
                {
                    "attribute_key": "employment_status",
                    "value": "active",
                    "value_type": "status",
                    "evidence_content": "Active employment",
                    "source_name": "HR Form",
                    "source_type": "user_provided",
                    "verification_status": "UNVERIFIED",
                },
            ],
        },
        headers=headers,
    )
    assert dec.status_code == 201, dec.text
    d = dec.json()
    assert d["decision_category"] == "REVIEW"
    assert len(d["conflicts"]) == 1

    audit = client.get(f"/api/v1/decisions/{d['id']}/audit", headers=headers)
    assert audit.status_code == 200
    assert audit.json()["integrity_verification"]["valid"] is True
