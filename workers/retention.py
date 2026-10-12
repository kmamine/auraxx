"""Scheduled biometric-data retention/purge job — architecture plan,
section 7. Deletes the underlying photo object once
`PhotoUpload.retain_until` has passed, and clears extracted landmark
coordinates for that session once all of its photos are purged —
coordinates are themselves biometric identifiers even without the source
image (see CLAUDE.md). DB rows are kept as an audit trail (upload/purge
timestamps); only the sensitive payloads are deleted.

Wired as an arq cron job in workers/worker.py (daily); also callable
directly — see scripts/run_retention_purge.py for a synchronous, on-demand
way to trigger a purge without waiting for the schedule.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from apps.api.app import models, storage
from apps.api.app.db import SessionLocal

# Caps how much one run does — a backlog just gets caught up over
# successive scheduled runs rather than one run blocking indefinitely.
BATCH_SIZE = 500


async def purge_expired_photos_task(ctx: dict[str, Any]) -> dict[str, int]:
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        expired = (
            db.query(models.PhotoUpload)
            .filter(models.PhotoUpload.retain_until < now, models.PhotoUpload.purged_at.is_(None))
            .limit(BATCH_SIZE)
            .all()
        )

        touched_sessions: set = set()
        for photo in expired:
            storage.delete_object(photo.object_storage_key)
            photo.purged_at = now
            touched_sessions.add(photo.analysis_session_id)

        # SessionLocal is autoflush=False (apps/api/app/db.py) — without
        # this, the "remaining" count query below would see each photo's
        # pre-update purged_at (still NULL) rather than the pending
        # in-memory change just made above, and never clear any landmarks.
        db.flush()

        landmark_sets_purged = 0
        for session_id in touched_sessions:
            # Only clear a session's landmark coordinates once every photo
            # in it has been purged — sessions share one retain_until
            # today (set together at upload time), but this stays correct
            # if that ever changes.
            remaining = (
                db.query(models.PhotoUpload)
                .filter(
                    models.PhotoUpload.analysis_session_id == session_id,
                    models.PhotoUpload.purged_at.is_(None),
                )
                .count()
            )
            if remaining > 0:
                continue

            for landmark_set in (
                db.query(models.LandmarkSet)
                .filter(
                    models.LandmarkSet.analysis_session_id == session_id,
                    models.LandmarkSet.purged_at.is_(None),
                )
                .all()
            ):
                landmark_set.points = {}
                landmark_set.skin_samples = {}
                landmark_set.purged_at = now
                landmark_sets_purged += 1

        db.commit()
        return {"photos_purged": len(expired), "landmark_sets_purged": landmark_sets_purged}
    finally:
        db.close()
