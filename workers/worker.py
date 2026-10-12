"""Arq task queue — see the architecture plan, section 2 and section 6
(Phase 0). Each pipeline stage is its own task so partial failure is
recoverable per-stage (e.g. redo just the recommendation stage without
re-running landmark extraction). Blocking calls (CV, sync DB) are pushed
off the event loop via asyncio.to_thread — simple and correct for Phase 1
scope; revisit with a proper async DB driver / process pool if per-worker
throughput becomes a bottleneck.

Run locally with: arq workers.worker.WorkerSettings
"""

from __future__ import annotations

import asyncio
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from arq import cron
from arq.connections import RedisSettings

from apps.api.app import models, storage
from apps.api.app.config import get_settings
from apps.api.app.db import SessionLocal
from apps.api.app.schemas import MeasurementPublic, RecommendationPublic, ReportPublic
from services.pipeline import measurements, recommendations  # noqa: F401  registration side-effects
from services.pipeline.engine import Visibility as EngineVisibility
from services.pipeline.engine import registry as default_registry
from services.pipeline.landmarks.extractor import extract_landmark_set
from services.pipeline.landmarks.types import LandmarkSet as PipelineLandmarkSet
from services.pipeline.validation.photo_quality import validate_photo
from workers.retention import purge_expired_photos_task

# Not a real model-version scheme yet — Phase 1 modules don't carry their
# own version numbers. Placeholder so Measurement.model_version has
# something meaningful once that exists.
MEASUREMENT_MODEL_VERSION = "phase1-v1"


def _ready_for_extraction(db: Any, session_uuid: uuid.UUID) -> bool:
    """A session is ready for landmark extraction once its required
    frontal photo has validated AND every other requested photo (just
    "profile", currently — SPEC 1.7/1.8's profile input is optional, see
    uploads.py's VALID_CAPTURE_CONTEXTS) has reached a terminal state
    (valid or rejected). A profile photo that gets rejected doesn't block
    the report — chin.py/nose_profile.py already handle a missing profile
    view by reporting "not assessed" rather than guessing, so extraction
    proceeds frontal-only in that case."""
    photos = db.query(models.PhotoUpload).filter_by(analysis_session_id=session_uuid).all()
    frontal = next((p for p in photos if p.capture_context == "frontal"), None)
    if frontal is None or frontal.status != models.UploadStatus.VALID:
        return False
    others = [p for p in photos if p.capture_context != "frontal"]
    return all(p.status != models.UploadStatus.PENDING for p in others)


async def validate_photo_task(ctx: dict[str, Any], photo_upload_id: str) -> None:
    """Stage 1 — see services/pipeline/validation/photo_quality.py. Each
    requested photo (frontal, and optionally profile) runs this
    independently; whichever one finishes last is the one that actually
    triggers extraction, via _ready_for_extraction above."""
    db = SessionLocal()
    try:
        photo = db.get(models.PhotoUpload, uuid.UUID(photo_upload_id))
        if photo is None:
            return

        with tempfile.TemporaryDirectory() as tmp:
            local_path = Path(tmp) / "photo.jpg"
            await asyncio.to_thread(storage.download_to_path, photo.object_storage_key, local_path)
            result = await asyncio.to_thread(validate_photo, local_path, photo.capture_context)

        if not result.is_valid:
            photo.status = models.UploadStatus.REJECTED
            photo.rejection_reason = result.rejection_reason
            db.commit()
        else:
            photo.status = models.UploadStatus.VALID
            db.commit()

        if _ready_for_extraction(db, photo.analysis_session_id):
            await ctx["redis"].enqueue_job("extract_landmarks_task", str(photo.analysis_session_id))
    finally:
        db.close()


async def extract_landmarks_task(ctx: dict[str, Any], analysis_session_id: str) -> None:
    """Stage 2 — see services/pipeline/landmarks/extractor.py. Fetches the
    frontal photo (required) and, if one validated, the profile photo
    too — extract_landmark_set() only adds profile_* midline points when
    a profile path is actually given."""
    db = SessionLocal()
    try:
        session_uuid = uuid.UUID(analysis_session_id)

        def _latest_valid(capture_context: str) -> models.PhotoUpload | None:
            return (
                db.query(models.PhotoUpload)
                .filter_by(
                    analysis_session_id=session_uuid,
                    capture_context=capture_context,
                    status=models.UploadStatus.VALID,
                )
                .order_by(models.PhotoUpload.uploaded_at.desc())
                .first()
            )

        frontal_photo = _latest_valid("frontal")
        if frontal_photo is None:
            return
        profile_photo = _latest_valid("profile")

        with tempfile.TemporaryDirectory() as tmp:
            frontal_path = Path(tmp) / "frontal.jpg"
            await asyncio.to_thread(storage.download_to_path, frontal_photo.object_storage_key, frontal_path)

            profile_path: Path | None = None
            if profile_photo is not None:
                profile_path = Path(tmp) / "profile.jpg"
                await asyncio.to_thread(storage.download_to_path, profile_photo.object_storage_key, profile_path)

            landmark_set = await asyncio.to_thread(extract_landmark_set, frontal_path, profile_path)

        db.add(
            models.LandmarkSet(
                analysis_session_id=session_uuid,
                points=landmark_set.points_as_json(),
                face_width_reference=landmark_set.face_width_reference,
                skin_samples=landmark_set.skin_samples_as_json(),
                extraction_model=landmark_set.extraction_model,
                extraction_model_version=landmark_set.extraction_model_version,
            )
        )
        db.commit()

        await ctx["redis"].enqueue_job("run_measurement_recommendation_dag_task", analysis_session_id)
    finally:
        db.close()


async def run_measurement_recommendation_dag_task(ctx: dict[str, Any], analysis_session_id: str) -> None:
    """Stage 3+4 — Layer A measurement fan-out and Layer B recommendation
    composition via services.pipeline.engine.registry.run(), persisting
    Measurement/Recommendation rows and assembling the Report. The
    visibility=public filter here is the second belt-and-suspenders check
    described in the architecture plan section 7 — the first is each
    module's own `visibility` declaration."""
    db = SessionLocal()
    try:
        session_uuid = uuid.UUID(analysis_session_id)
        session = db.get(models.AnalysisSession, session_uuid)
        if session is None:
            return
        row = (
            db.query(models.LandmarkSet)
            .filter_by(analysis_session_id=session_uuid)
            .order_by(models.LandmarkSet.created_at.desc())
            .first()
        )
        if row is None:
            return

        landmark_set = PipelineLandmarkSet(
            points=PipelineLandmarkSet.points_from_json(row.points),
            face_width_reference=row.face_width_reference,
            skin_samples=PipelineLandmarkSet.skin_samples_from_json(row.skin_samples or {}),
            extraction_model=row.extraction_model,
            extraction_model_version=row.extraction_model_version,
        )

        measurements_out, recommendations_out = await asyncio.to_thread(
            default_registry.run, landmark_set, session.client_preferences or {}
        )

        measurement_public: list[MeasurementPublic] = []
        for variable_id, m in measurements_out.items():
            db.add(
                models.Measurement(
                    analysis_session_id=session_uuid,
                    variable_id=variable_id,
                    raw_value=m.raw_value,
                    display_value=m.display_value,
                    visibility=models.Visibility(m.visibility.value),
                    model_version=MEASUREMENT_MODEL_VERSION,
                )
            )
            if m.visibility is EngineVisibility.PUBLIC:
                measurement_public.append(
                    MeasurementPublic(variable_id=variable_id, display_value=m.display_value)
                )

        recommendation_public: list[RecommendationPublic] = []
        for recommendation_id, r in recommendations_out.items():
            db.add(
                models.Recommendation(
                    analysis_session_id=session_uuid,
                    recommendation_id=recommendation_id,
                    output=r.output,
                    input_measurement_ids=list(r.input_measurement_ids),
                )
            )
            recommendation_public.append(
                RecommendationPublic(
                    recommendation_id=recommendation_id,
                    output=r.output,
                    input_measurement_ids=list(r.input_measurement_ids),
                )
            )

        generated_at = datetime.now(timezone.utc)
        report = ReportPublic(
            analysis_session_id=analysis_session_id,
            measurements=measurement_public,
            recommendations=recommendation_public,
            generated_at=generated_at.isoformat(),
        )

        existing = db.query(models.Report).filter_by(analysis_session_id=session_uuid).one_or_none()
        if existing is not None:
            existing.rendered_content = report.model_dump()
            existing.generated_at = generated_at
        else:
            db.add(
                models.Report(
                    analysis_session_id=session_uuid,
                    rendered_content=report.model_dump(),
                    generated_at=generated_at,
                )
            )

        db.commit()
    finally:
        db.close()


class WorkerSettings:
    functions = [
        validate_photo_task,
        extract_landmarks_task,
        run_measurement_recommendation_dag_task,
        purge_expired_photos_task,
    ]
    # Daily at 03:00 — see workers/retention.py. Also directly callable
    # on-demand (enqueue_job or scripts/run_retention_purge.py) since it's
    # in `functions` too, not just scheduled.
    cron_jobs = [cron(purge_expired_photos_task, hour=3, minute=0)]
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
