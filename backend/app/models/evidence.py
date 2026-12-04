import uuid
from datetime import datetime
from sqlalchemy import String, Text, Float, Boolean, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin, utc_now
from app.models.auth import MYSQL_ARGS


class EvidenceSource(Base, TimestampMixin):
    __tablename__ = "evidence_sources"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    # user_provided, uploaded_document, public_dataset, external_api, system_generated, independently_verified
    source_reference: Mapped[str] = mapped_column(String(512), nullable=False)
    reliability_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    lineage_metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    evidence_items = relationship("Evidence", back_populates="source")


class Evidence(Base, TimestampMixin):
    __tablename__ = "evidence"
    __table_args__ = (
        Index("ix_evidence_decision_attr", "decision_id", "attribute_key"),
        MYSQL_ARGS,
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("evidence_sources.id", ondelete="RESTRICT"), nullable=False
    )
    attribute_key: Mapped[str] = mapped_column(String(128), nullable=False)
    evidence_content: Mapped[str] = mapped_column(Text, nullable=False)
    extracted_fact: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    normalized_value: Mapped[str] = mapped_column(String(255), nullable=False)
    value_type: Mapped[str] = mapped_column(String(32), default="string", nullable=False)  # numeric, categorical, date, status, string
    evidence_category: Mapped[str] = mapped_column(String(64), nullable=False)
    reliability_score: Mapped[float] = mapped_column(Float, default=50.0, nullable=False)
    collection_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), default="UNVERIFIED", nullable=False)
    supporting_or_conflicting: Mapped[str] = mapped_column(String(32), default="NEUTRAL", nullable=False)
    provenance_metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    decision = relationship("Decision", back_populates="evidence_items")
    source = relationship("EvidenceSource", back_populates="evidence_items")


class EvidenceRelationship(Base, TimestampMixin):
    __tablename__ = "evidence_relationships"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    from_node_id: Mapped[str] = mapped_column(String(64), nullable=False)
    from_node_type: Mapped[str] = mapped_column(String(32), nullable=False)
    to_node_id: Mapped[str] = mapped_column(String(64), nullable=False)
    to_node_type: Mapped[str] = mapped_column(String(32), nullable=False)
    relationship_type: Mapped[str] = mapped_column(String(32), nullable=False)
    # SUPPORTS, CONTRADICTS, DERIVED_FROM, DEPENDS_ON, TRIGGERS, MISSING, VALIDATES, PREDICTS
    weight: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    rel_metadata: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class EvidenceConflict(Base, TimestampMixin):
    __tablename__ = "evidence_conflicts"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    evidence_a_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("evidence.id", ondelete="CASCADE"), nullable=False
    )
    evidence_b_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("evidence.id", ondelete="CASCADE"), nullable=False
    )
    attribute_key: Mapped[str] = mapped_column(String(128), nullable=False)
    conflict_type: Mapped[str] = mapped_column(String(32), nullable=False)  # numeric, categorical, date, status, duplicate
    severity: Mapped[str] = mapped_column(String(32), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    severity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    decision_impact: Mapped[str] = mapped_column(Text, nullable=False)
    resolution_status: Mapped[str] = mapped_column(String(32), default="UNRESOLVED", nullable=False)

    decision = relationship("Decision", back_populates="conflicts")


class MissingInformation(Base, TimestampMixin):
    __tablename__ = "missing_information"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    field_name: Mapped[str] = mapped_column(String(128), nullable=False)
    importance: Mapped[str] = mapped_column(String(32), nullable=False)  # MANDATORY, RECOMMENDED, OPTIONAL
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    expected_evidence: Mapped[str] = mapped_column(String(255), nullable=False)
    decision_impact: Mapped[str] = mapped_column(Text, nullable=False)
    resolution_status: Mapped[str] = mapped_column(String(32), default="MISSING", nullable=False)

    decision = relationship("Decision", back_populates="missing_items")
