import uuid
from sqlalchemy import String, Text, Float, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin
from app.models.auth import MYSQL_ARGS


class Decision(Base, TimestampMixin):
    __tablename__ = "decisions"
    __table_args__ = (
        Index("ix_decisions_org_domain", "organization_id", "domain"),
        Index("ix_decisions_category", "decision_category"),
        MYSQL_ARGS,
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_by: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False)  # financial_risk, insurance_claims, enterprise_decision
    decision_category: Mapped[str] = mapped_column(String(32), nullable=False)  # APPROVE, REJECT, REVIEW, INSUFFICIENT_EVIDENCE
    engine_version: Mapped[str] = mapped_column(String(32), default="1.0.0", nullable=False)
    policy_version_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("policy_versions.id", ondelete="SET NULL"), nullable=True
    )
    model_version_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("model_versions.id", ondelete="SET NULL"), nullable=True
    )
    input_summary: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    rules_triggered: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    reasoning_trace: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    predicted_outcome: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="EVALUATED", nullable=False)
    parent_decision_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    evidence_items = relationship("Evidence", back_populates="decision", cascade="all, delete-orphan")
    conflicts = relationship("EvidenceConflict", back_populates="decision", cascade="all, delete-orphan")
    missing_items = relationship("MissingInformation", back_populates="decision", cascade="all, delete-orphan")
    confidence_assessment = relationship(
        "ConfidenceAssessment", back_populates="decision", uselist=False, cascade="all, delete-orphan"
    )
    audit_events = relationship("AuditEvent", back_populates="decision", cascade="all, delete-orphan")
    feedbacks = relationship("OutcomeFeedback", back_populates="decision", cascade="all, delete-orphan")
    reviews = relationship("HumanReview", back_populates="decision", cascade="all, delete-orphan")


class ConfidenceAssessment(Base, TimestampMixin):
    __tablename__ = "confidence_assessments"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    overall_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence_category: Mapped[str] = mapped_column(String(32), nullable=False)
    score_type: Mapped[str] = mapped_column(String(32), default="heuristic", nullable=False)
    evidence_quality: Mapped[float] = mapped_column(Float, nullable=False)
    source_reliability: Mapped[float] = mapped_column(Float, nullable=False)
    completeness: Mapped[float] = mapped_column(Float, nullable=False)
    consistency: Mapped[float] = mapped_column(Float, nullable=False)
    policy_coverage: Mapped[float] = mapped_column(Float, nullable=False)
    model_reliability: Mapped[float] = mapped_column(Float, nullable=False)
    weights_used: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    positive_contributors: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    negative_contributors: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    uncertainty_factors: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)

    decision = relationship("Decision", back_populates="confidence_assessment")
