import uuid
from datetime import datetime
from sqlalchemy import String, Text, Float, Integer, Boolean, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base, TimestampMixin, utc_now
from app.models.auth import MYSQL_ARGS


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_decision_seq", "decision_id", "sequence_number"),
        MYSQL_ARGS,
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    event_type: Mapped[str] = mapped_column(String(64), nullable=False)
    payload: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    previous_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    event_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    decision = relationship("Decision", back_populates="audit_events")


class OutcomeFeedback(Base, TimestampMixin):
    __tablename__ = "outcome_feedback"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    recorded_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    observed_outcome: Mapped[str] = mapped_column(String(64), nullable=False)
    outcome_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    prediction_correct: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    prediction_error: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)

    decision = relationship("Decision", back_populates="feedbacks")
    attributions = relationship("ErrorAttribution", back_populates="feedback", cascade="all, delete-orphan")


class ErrorAttribution(Base, TimestampMixin):
    __tablename__ = "error_attributions"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    feedback_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("outcome_feedback.id", ondelete="CASCADE"), nullable=False, index=True
    )
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    attribution_category: Mapped[str] = mapped_column(String(64), nullable=False)
    confidence_level: Mapped[str] = mapped_column(String(32), default="POSSIBLE_PATTERN", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_signals: Mapped[list] = mapped_column(JSON, default=list, nullable=False)

    feedback = relationship("OutcomeFeedback", back_populates="attributions")


class CalibrationModel(Base, TimestampMixin):
    __tablename__ = "calibration_models"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    domain: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    method: Mapped[str] = mapped_column(String(32), nullable=False)  # isotonic, platt
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    sample_size: Mapped[int] = mapped_column(Integer, nullable=False)
    brier_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ece_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    reliability_bins: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    parameters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class DatasetRegistry(Base, TimestampMixin):
    __tablename__ = "dataset_registry"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    provider: Mapped[str] = mapped_column(String(255), nullable=False)
    source_url: Mapped[str] = mapped_column(String(512), nullable=False)
    license_name: Mapped[str] = mapped_column(String(128), nullable=False)
    data_provenance_type: Mapped[str] = mapped_column(String(64), nullable=False)
    # original_real_world, preprocessed_real_world, derived_features, synthetic_test_data
    version: Mapped[str] = mapped_column(String(32), default="1.0", nullable=False)
    record_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    field_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    intended_purpose: Mapped[str] = mapped_column(Text, nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)
    quality_report: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    retrieval_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)


class HumanReview(Base, TimestampMixin):
    __tablename__ = "human_reviews"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    decision_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("decisions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    reviewer_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    review_action: Mapped[str] = mapped_column(String(32), nullable=False)  # APPROVE, REJECT, ESCALATE, REQUEST_EVIDENCE
    rationale: Mapped[str] = mapped_column(Text, nullable=False)

    decision = relationship("Decision", back_populates="reviews")


class UploadedFile(Base, TimestampMixin):
    __tablename__ = "uploaded_files"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    uploaded_by: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(512), nullable=False)
    content_type: Mapped[str] = mapped_column(String(128), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    sha256_checksum: Mapped[str] = mapped_column(String(64), nullable=False)
    extraction_summary: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class ModelVersion(Base, TimestampMixin):
    __tablename__ = "model_versions"
    __table_args__ = (MYSQL_ARGS,)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    domain: Mapped[str] = mapped_column(String(64), nullable=False)
    version: Mapped[str] = mapped_column(String(32), nullable=False)
    algorithm: Mapped[str] = mapped_column(String(64), nullable=False)
    training_samples: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
