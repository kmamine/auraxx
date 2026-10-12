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


async def validate_photo_task(ctx: dict[str, Any], photo_upload_id: str) -> None:
    """Stage 1 — see services/pipeline/validation/photo_quality.py."""
    db = SessionLocal()
    try:
        photo = db.get(models.PhotoUpload, uuid.UUID(photo_upload_id))
        if photo is None:
            return

        with tempfile.TemporaryDirectory() as tmp:
            local_path = Path(tmp) / "photo.jpg"
            await asyncio.to_thread(storage.download_to_path, photo.object_storage_key, local_path)
            result = await asyncio.to_thread(validate_photo, local_path)

        if not result.is_valid:
            photo.status = models.UploadStatus.REJECTED
            photo.rejection_reason = result.rejection_reason
            db.commit()
            return

        photo.status = models.UploadStatus.VALID
        db.commit()

        if photo.capture_context == "frontal":
            await ctx["redis"].enqueue_job("extract_landmarks_task", str(photo.analysis_session_id))
    finally:
        db.close()


async def extract_landmarks_task(ctx: dict[str, Any], analysis_session_id: str) -> None:
    """Stage 2 — see services/pipeline/landmarks/extractor.py."""
    db = SessionLocal()
    try:
        session_uuid = uuid.UUID(analysis_session_id)
        photo = (
            db.query(models.PhotoUpload)
            .filter_by(
                analysis_session_id=session_uuid,
                capture_context="frontal",
                status=models.UploadStatus.VALID,
            )
            .order_by(models.PhotoUpload.uploaded_at.desc())
            .first()
        )
        if photo is None:
            return

        with tempfile.TemporaryDirectory() as tmp:
            local_path = Path(tmp) / "photo.jpg"
            await asyncio.to_thread(storage.download_to_path, photo.object_storage_key, local_path)
            landmark_set = await asyncio.to_thread(extract_landmark_set, local_path)

        db.add(
            models.LandmarkSet(
                analysis_session_id=session_uuid,
                points=landmark_set.points_as_json(),
                face_width_reference=landmark_set.face_width_reference,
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
            extraction_model=row.extraction_model,
            extraction_model_version=row.extraction_model_version,
        )

        measurements_out, recommendations_out = await asyncio.to_thread(default_registry.run, landmark_set)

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
