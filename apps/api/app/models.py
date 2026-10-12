"""SQLAlchemy models — see the architecture plan, section 4, for the
entity/relationship rationale (traceability, biometric-data handling,
structural enforcement of the "do NOT display" constraints).
"""

from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class UploadStatus(str, enum.Enum):
    PENDING = "pending"
    VALID = "valid"
    REJECTED = "rejected"


class Visibility(str, enum.Enum):
    PUBLIC = "public"
    INTERNAL_ONLY = "internal_only"


# User identity/credentials are owned entirely by the self-hosted
# Supabase Auth stack (infra/supabase/), in its own Postgres instance —
# there is no `users` table here and no cross-database foreign key is
# possible. `user_id` columns below store the Supabase-issued user UUID
# (the JWT's `sub` claim, see apps/api/app/deps.py) as a plain indexed
# column.


class ConsentRecord(Base):
    """Audit trail: which consent copy the user agreed to, and when —
    CLAUDE.md principle 5 and biometric-data handling (plan section 7).
    Kept in our own domain DB (rather than Supabase's) so it's queryable
    alongside AnalysisSession/Report without crossing databases."""

    __tablename__ = "consent_records"

    id: Mapped[uuid.UUID] = _uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    consent_version: Mapped[str] = mapped_column(String(50))
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)


class PhotoUpload(Base):
    __tablename__ = "photo_uploads"

    id: Mapped[uuid.UUID] = _uuid_pk()
    analysis_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_sessions.id"), index=True
    )
    # Object-storage key only — raw image bytes never live in Postgres.
    object_storage_key: Mapped[str] = mapped_column(String(512))
    capture_context: Mapped[str] = mapped_column(String(20))  # "frontal" | "profile"
    status: Mapped[UploadStatus] = mapped_column(default=UploadStatus.PENDING)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    # Scheduled purge job (plan section 7) deletes the object once past this.
    retain_until: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Set by workers/retention.py once the S3 object has actually been
    # deleted. The row itself (and object_storage_key, which is an opaque
    # path — not biometric data on its own) is kept as an audit trail;
    # only the underlying photo bytes are purged.
    purged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    analysis_session: Mapped["AnalysisSession"] = relationship(back_populates="photo_uploads")


class LandmarkSet(Base):
    __tablename__ = "landmark_sets"

    id: Mapped[uuid.UUID] = _uuid_pk()
    analysis_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_sessions.id"), index=True
    )
    points: Mapped[dict] = mapped_column(JSONB)
    face_width_reference: Mapped[float]
    # SPEC.md §2 skin-patch color/texture samples (see
    # services/pipeline/landmarks/types.py's SkinPatchStats) — same
    # biometric-data treatment as `points`, cleared alongside it by the
    # retention purge below. Defaults to {} for rows written before this
    # column existed.
    skin_samples: Mapped[dict] = mapped_column(JSONB, default=dict)
    extraction_model: Mapped[str] = mapped_column(String(100))
    extraction_model_version: Mapped[str] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    # Set by workers/retention.py alongside the owning session's photo(s)
    # being purged — landmark coordinates are themselves biometric
    # identifiers even without the source image (see CLAUDE.md), so they
    # get cleared too, not just the photo. `points` becomes `{}`.
    purged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    analysis_session: Mapped["AnalysisSession"] = relationship(back_populates="landmark_sets")


class AnalysisSession(Base):
    __tablename__ = "analysis_sessions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    # SPEC.md 6.1a/6.2's client-chosen styling goals (e.g.
    # {"attention_goal": "stand_out", "presentation_goal": "more_structured"})
    # -- passed straight through to services.pipeline.engine.registry.run()'s
    # client_preferences param by workers/worker.py. Not biometric data, so
    # not touched by the retention purge. Empty dict means no preference
    # given; the recommendation nodes that read client_preference:* handle
    # a missing key by asking for one rather than guessing a direction
    # (see feature_distinctiveness.py/gendered_styling.py).
    client_preferences: Mapped[dict] = mapped_column(JSONB, default=dict)

    photo_uploads: Mapped[list[PhotoUpload]] = relationship(back_populates="analysis_session")
    landmark_sets: Mapped[list[LandmarkSet]] = relationship(back_populates="analysis_session")
    measurements: Mapped[list["Measurement"]] = relationship(back_populates="analysis_session")
    recommendations: Mapped[list["Recommendation"]] = relationship(back_populates="analysis_session")
    report: Mapped["Report"] = relationship(back_populates="analysis_session", uselist=False)


class Measurement(Base):
    """One row per SPEC.md §1-3 (Layer A) variable computed for a session.

    `raw_value` vs `display_value` is where "never display raw symmetry %"
    lives structurally (plan section 7) — only `display_value`, and only
    when `visibility` is PUBLIC, may ever be serialized to a client.
    """

    __tablename__ = "measurements"

    id: Mapped[uuid.UUID] = _uuid_pk()
    analysis_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_sessions.id"), index=True
    )
    variable_id: Mapped[str] = mapped_column(String(100))  # e.g. "1.3_jaw_shape"
    raw_value: Mapped[dict] = mapped_column(JSONB)
    display_value: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    visibility: Mapped[Visibility]
    model_version: Mapped[str] = mapped_column(String(50))
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    analysis_session: Mapped[AnalysisSession] = relationship(back_populates="measurements")


class Recommendation(Base):
    """One row per SPEC.md §4-6 (Layer B) composite output."""

    __tablename__ = "recommendations"

    id: Mapped[uuid.UUID] = _uuid_pk()
    analysis_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_sessions.id"), index=True
    )
    recommendation_id: Mapped[str] = mapped_column(String(100))  # e.g. "4.1_beard_shape"
    output: Mapped[dict] = mapped_column(JSONB)
    # Explicit traceability link back to the Measurement rows that fed this
    # rule — CLAUDE.md principle 4, made structural rather than convention.
    input_measurement_ids: Mapped[list[str]] = mapped_column(ARRAY(String))
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    analysis_session: Mapped[AnalysisSession] = relationship(back_populates="recommendations")


class Report(Base):
    """Client-facing assembled + versioned view of a session — stable even
    if recommendation logic changes later."""

    __tablename__ = "reports"

    id: Mapped[uuid.UUID] = _uuid_pk()
    analysis_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("analysis_sessions.id"), unique=True
    )
    rendered_content: Mapped[dict] = mapped_column(JSONB)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    viewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    analysis_session: Mapped[AnalysisSession] = relationship(back_populates="report")
