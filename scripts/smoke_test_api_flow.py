"""Exercises the real upload -> worker -> report flow end-to-end against
live infra: create an AnalysisSession, upload a real photo directly to a
presigned MinIO URL, mark it complete (enqueues the arq job chain), poll
the report endpoint, and assert the response shape (including that the
internal-only symmetry measurement never leaks into the public report).

An optional second photo is treated as a profile capture — exercises the
worker's two-photo path (workers/worker.py's `_ready_for_extraction` gate
+ dual-photo `extract_landmark_set`) and asserts the profile-gated
measurements (1.7_chin's projection, 1.8_nose_profile) come back assessed
rather than "not assessed", proving the second photo actually reached the
extractor rather than silently being ignored.

Needs, all running first:
  - `docker compose -f infra/docker-compose.yml up -d postgres redis minio`
  - Alembic migrations applied: `cd apps/api && alembic upgrade head`
  - A real arq worker: `python -m arq workers.worker.WorkerSettings`
  - The full backend dependency set installed: `pip install -e ".[dev]"`

If running all of this from the host (not inside the Docker network), the
docker-hostname URLs in infra/.env (postgres/redis/minio) won't resolve —
override with localhost variants, e.g.:
    DATABASE_URL=postgresql+psycopg://facial_analysis:dev_password_change_me@localhost:5432/facial_analysis
    REDIS_URL=redis://localhost:6379/0
    S3_ENDPOINT_URL=http://localhost:9000

Usage: python scripts/smoke_test_api_flow.py [path/to/frontal.jpg] [path/to/profile.jpg]
"""

from __future__ import annotations

import json
import sys
import time
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

import httpx
import jwt
from fastapi.testclient import TestClient

from apps.api.app.config import get_settings
from apps.api.app.main import app

POLL_ATTEMPTS = 30
POLL_INTERVAL_SECONDS = 2


def make_test_jwt(secret: str) -> str:
    """Synthetic Supabase-shaped JWT — no live Supabase stack needed,
    matches how apps/api actually verifies tokens (shared-secret HS256,
    stateless). See apps/api/app/deps.py."""
    return jwt.encode(
        {
            "sub": str(uuid.uuid4()),
            "email": "smoke-test@example.com",
            "aud": "authenticated",
            "role": "authenticated",
            "user_metadata": {"date_of_birth": "1990-01-01"},
        },
        secret,
        algorithm="HS256",
    )


def main() -> None:
    settings = get_settings()
    default_photo = REPO_ROOT / "data" / "test-photos" / "sfhq-sample" / "SFHQ_pt3_00000010.jpg"
    frontal_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_photo
    profile_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    if not frontal_path.exists():
        print(f"No photo at {frontal_path} — pass a path or populate data/test-photos/.")
        sys.exit(1)
    if profile_path is not None and not profile_path.exists():
        print(f"No profile photo at {profile_path}.")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {make_test_jwt(settings.supabase_jwt_secret)}"}
    capture_contexts = ["frontal", "profile"] if profile_path is not None else ["frontal"]

    with TestClient(app) as client:
        r = client.post("/analysis-sessions", json={"capture_contexts": capture_contexts}, headers=headers)
        print("POST /analysis-sessions ->", r.status_code)
        r.raise_for_status()
        body = r.json()
        session_id = body["analysis_session_id"]
        uploads_by_context = {u["capture_context"]: u for u in body["uploads"]}

        photo_paths = {"frontal": frontal_path}
        if profile_path is not None:
            photo_paths["profile"] = profile_path

        for context, path in photo_paths.items():
            upload = uploads_by_context[context]
            # Presigned POST (not PUT) -- see apps/api/app/storage.py's
            # generate_presigned_upload_post; S3/MinIO enforces the
            # Content-Length-Range condition in "fields" server-side.
            post_resp = httpx.post(
                upload["upload_url"],
                data=upload["upload_fields"],
                files={"file": (path.name, path.read_bytes(), "image/jpeg")},
            )
            print(f"POST {context} to presigned URL ->", post_resp.status_code)
            post_resp.raise_for_status()

            r = client.post(
                f"/analysis-sessions/{session_id}/photos/{upload['photo_upload_id']}/complete",
                headers=headers,
            )
            print(f"POST .../complete ({context}) ->", r.status_code)
            r.raise_for_status()

        report = None
        for attempt in range(POLL_ATTEMPTS):
            r = client.get(f"/analysis-sessions/{session_id}/report", headers=headers)
            if r.status_code == 200:
                report = r.json()
                break
            print(f"  poll {attempt}: {r.status_code} {r.json().get('detail')}")
            time.sleep(POLL_INTERVAL_SECONDS)

        if report is None:
            print("\nReport never became ready — is a real arq worker running and consuming jobs?")
            sys.exit(1)

        print("\n--- REPORT ---")
        print(json.dumps(report, indent=2))

        variable_ids = {m["variable_id"] for m in report["measurements"]}
        assert "1.5_symmetry" not in variable_ids, "internal-only measurement leaked into public report!"
        assert "1.1_face_shape" in variable_ids
        assert "1.6_ear_shape" not in variable_ids, "stub measurement should never appear in output"
        rec_ids = {rec["recommendation_id"] for rec in report["recommendations"]}
        assert {"4.1_beard_shape", "5.1_glasses_frames"} <= rec_ids

        if profile_path is not None:
            chin = next(m for m in report["measurements"] if m["variable_id"] == "1.7_chin")
            nose = next(m for m in report["measurements"] if m["variable_id"] == "1.8_nose_profile")
            assert chin["display_value"]["projection"] != "not assessed (no profile photo provided)", (
                "profile photo was uploaded but chin projection still reports not-assessed — "
                "worker's two-photo path isn't actually feeding the profile photo to the extractor"
            )
            assert nose["display_value"]["category"] != "not assessed (no profile photo provided)", (
                "profile photo was uploaded but nose_profile still reports not-assessed"
            )
            print("\nProfile-photo path confirmed: chin/nose_profile came back assessed, not stubbed.")

        print("\nAll assertions passed.")


if __name__ == "__main__":
    main()
