"""Ingestion API — see the architecture plan, section 2 (Ingestion API).

Creates an AnalysisSession and issues short-TTL signed upload URLs so raw
photo bytes go straight to object storage rather than transiting this
server. `require_adult_verified_user` is the age-gate enforcement point
(plan section 7) — every route here depends on it.

The client PUTs each photo directly to its presigned URL, then calls the
`.../complete` route to hand off to the worker pipeline — this repo uses
a client-called completion endpoint rather than an S3 event webhook
(simpler for local dev with MinIO, no extra webhook plumbing; revisit if
a client that never calls back becomes a real problem).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone

from arq.connections import ArqRedis
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas, storage
from ..db import get_db
from ..deps import CurrentUser, get_arq_redis, require_adult_verified_user

router = APIRouter(prefix="/analysis-sessions", tags=["uploads"])

# Scheduled purge job (plan section 7) deletes the underlying object past
# this window — not implemented as a running job yet, just the timestamp
# each PhotoUpload carries so that job has something to act on.
RETENTION_DAYS = 90

VALID_CAPTURE_CONTEXTS = {"frontal", "profile"}

# SPEC.md 6.1a/6.2's client-chosen styling goals (see
# services/pipeline/recommendations/feature_distinctiveness.py/
# gendered_styling.py for how each is consumed). A key simply absent
# from client_preferences is treated as "no goal given" by those nodes —
# this dict is only for rejecting a *present but invalid* key/value, not
# for requiring every key.
VALID_CLIENT_PREFERENCES = {
    "attention_goal": {"stand_out", "blend_in", "keep_as_is"},
    "presentation_goal": {"more_structured", "more_soft", "keep_as_is"},
}


@router.post("", response_model=schemas.AnalysisSessionCreateResponse, status_code=status.HTTP_201_CREATED)
def create_analysis_session(
    body: schemas.AnalysisSessionCreate,
    user: CurrentUser = Depends(require_adult_verified_user),
    db: Session = Depends(get_db),
) -> schemas.AnalysisSessionCreateResponse:
    invalid = set(body.capture_contexts) - VALID_CAPTURE_CONTEXTS
    if invalid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown capture context(s): {sorted(invalid)}. Valid: {sorted(VALID_CAPTURE_CONTEXTS)}.",
        )
    if "frontal" not in body.capture_contexts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A frontal photo is required (profile is optional).",
        )
    for key, value in body.client_preferences.items():
        if key not in VALID_CLIENT_PREFERENCES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unknown client preference '{key}'. Valid: {sorted(VALID_CLIENT_PREFERENCES)}.",
            )
        if value not in VALID_CLIENT_PREFERENCES[key]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid value for '{key}': {value!r}. Valid: {sorted(VALID_CLIENT_PREFERENCES[key])}.",
            )

    session = models.AnalysisSession(user_id=uuid.UUID(user.id), client_preferences=body.client_preferences)
    db.add(session)
    db.flush()  # populate session.id without committing yet

    retain_until = datetime.now(timezone.utc) + timedelta(days=RETENTION_DAYS)
    uploads: list[schemas.PhotoUploadTarget] = []
    for capture_context in body.capture_contexts:
        object_key = storage.build_object_key(session.id, capture_context)
        photo = models.PhotoUpload(
            analysis_session_id=session.id,
            object_storage_key=object_key,
            capture_context=capture_context,
            status=models.UploadStatus.PENDING,
            retain_until=retain_until,
        )
        db.add(photo)
        db.flush()
        presigned_post = storage.generate_presigned_upload_post(object_key)
        uploads.append(
            schemas.PhotoUploadTarget(
                photo_upload_id=str(photo.id),
                capture_context=capture_context,
                upload_url=presigned_post["url"],
                upload_fields=presigned_post["fields"],
                object_storage_key=object_key,
            )
        )

    db.commit()
    return schemas.AnalysisSessionCreateResponse(analysis_session_id=str(session.id), uploads=uploads)


@router.post("/{session_id}/photos/{photo_id}/complete", status_code=status.HTTP_202_ACCEPTED)
async def mark_photo_uploaded(
    session_id: uuid.UUID,
    photo_id: uuid.UUID,
    user: CurrentUser = Depends(require_adult_verified_user),
    db: Session = Depends(get_db),
    arq_redis: ArqRedis = Depends(get_arq_redis),
) -> dict:
    session = db.get(models.AnalysisSession, session_id)
    if session is None or session.user_id != uuid.UUID(user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis session not found.")

    photo = db.get(models.PhotoUpload, photo_id)
    if photo is None or photo.analysis_session_id != session_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Upload not found.")

    await arq_redis.enqueue_job("validate_photo_task", str(photo.id))
    return {"status": "processing"}


@router.get("/{session_id}/report", response_model=schemas.ReportPublic)
def get_report(
    session_id: uuid.UUID,
    user: CurrentUser = Depends(require_adult_verified_user),
    db: Session = Depends(get_db),
) -> schemas.ReportPublic:
    session = db.get(models.AnalysisSession, session_id)
    if session is None or session.user_id != uuid.UUID(user.id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis session not found.")

    report = db.query(models.Report).filter_by(analysis_session_id=session_id).one_or_none()
    if report is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not ready yet.")

    return schemas.ReportPublic(**report.rendered_content)
