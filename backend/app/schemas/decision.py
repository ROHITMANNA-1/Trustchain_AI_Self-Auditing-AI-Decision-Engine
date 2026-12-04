from datetime import datetime
from typing import Any, Literal
from pydantic import BaseModel, Field


DomainType = Literal["financial_risk", "insurance_claims", "enterprise_decision"]
SourceType = Literal[
    "user_provided",
    "uploaded_document",
    "public_dataset",
    "external_api",
    "system_generated",
    "independently_verified",
]
VerificationStatus = Literal["UNVERIFIED", "PENDING", "VERIFIED", "DISPUTED"]


class EvidenceInput(BaseModel):
    attribute_key: str = Field(..., min_length=1, max_length=128)
    value: Any
    value_type: Literal["numeric", "categorical", "date", "status", "string"] = "string"
    evidence_content: str = Field(..., min_length=1, max_length=4000)
    evidence_category: str = Field(default="general", max_length=64)
    source_name: str = Field(..., min_length=1, max_length=255)
    source_type: SourceType = "user_provided"
    source_reference: str = Field(default="manual_entry", max_length=512)
    reliability_score: float = Field(default=60.0, ge=0.0, le=100.0)
    verification_status: VerificationStatus = "UNVERIFIED"
    provenance_metadata: dict[str, Any] = Field(default_factory=dict)


class DecisionCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=255)
    domain: DomainType
    policy_version_id: str | None = None
    input_summary: dict[str, Any] = Field(default_factory=dict)
    evidence: list[EvidenceInput] = Field(default_factory=list)
    confidence_weights: dict[str, float] | None = None


class EvidenceOut(BaseModel):
    id: str
    decision_id: str
    source_id: str
    source_name: str | None = None
    source_type: str | None = None
    source_reference: str | None = None
    attribute_key: str
    evidence_content: str
    extracted_fact: dict[str, Any]
    normalized_value: str
    value_type: str
    evidence_category: str
    reliability_score: float
    collection_timestamp: datetime
    verification_status: str
    supporting_or_conflicting: str
    provenance_metadata: dict[str, Any]

    model_config = {"from_attributes": True}


class ConflictOut(BaseModel):
    id: str
    decision_id: str
    evidence_a_id: str
    evidence_b_id: str
    attribute_key: str
    conflict_type: str
    severity: str
    severity_score: float
    explanation: str
    decision_impact: str
    resolution_status: str

    model_config = {"from_attributes": True}


class MissingInfoOut(BaseModel):
    id: str
    decision_id: str
    field_name: str
    importance: str
    reason: str
    expected_evidence: str
    decision_impact: str
    resolution_status: str

    model_config = {"from_attributes": True}


class ConfidenceOut(BaseModel):
    overall_score: float
    confidence_category: str
    score_type: str
    evidence_quality: float
    source_reliability: float
    completeness: float
    consistency: float
    policy_coverage: float
    model_reliability: float
    weights_used: dict[str, float]
    positive_contributors: list[str]
    negative_contributors: list[str]
    uncertainty_factors: list[str]
    limitations: str

    model_config = {"from_attributes": True}


class DecisionSummaryOut(BaseModel):
    id: str
    title: str
    domain: str
    decision_category: str
    status: str
    engine_version: str
    policy_version_id: str | None = None
    explanation: str
    created_at: datetime
    confidence_score: float | None = None
    confidence_category: str | None = None
    conflict_count: int = 0
    missing_count: int = 0


class DecisionDetailOut(BaseModel):
    id: str
    organization_id: str
    title: str
    domain: str
    decision_category: str
    engine_version: str
    policy_version_id: str | None = None
    input_summary: dict[str, Any]
    rules_triggered: list[dict[str, Any]]
    reasoning_trace: list[dict[str, Any]]
    predicted_outcome: dict[str, Any]
    explanation: str
    status: str
    created_at: datetime
    confidence: ConfidenceOut | None = None
    evidence: list[EvidenceOut] = Field(default_factory=list)
    conflicts: list[ConflictOut] = Field(default_factory=list)
    missing_information: list[MissingInfoOut] = Field(default_factory=list)


class FeedbackRequest(BaseModel):
    observed_outcome: str = Field(..., min_length=1, max_length=64)
    outcome_value: float | None = None
    notes: str = Field(default="", max_length=2000)


class ReviewRequest(BaseModel):
    review_action: Literal["APPROVE", "REJECT", "ESCALATE", "REQUEST_EVIDENCE"]
    rationale: str = Field(..., min_length=3, max_length=2000)


class CounterfactualRequest(BaseModel):
    decision_id: str
    modified_evidence: list[EvidenceInput] = Field(default_factory=list)
    resolve_conflicts: bool = False
    verify_all_sources: bool = False
    policy_overrides: dict[str, Any] | None = None


class PolicySimulateRequest(BaseModel):
    domain: DomainType
    evidence: list[EvidenceInput]
    custom_rules: list[dict[str, Any]]
    mandatory_fields: list[str] = Field(default_factory=list)


class AuditVerifyRequest(BaseModel):
    decision_id: str | None = None
