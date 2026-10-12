"""Exercises the real upload -> worker -> report flow end-to-end against
live infra: create an AnalysisSession, upload a real photo directly to a
presigned MinIO URL, mark it complete (enqueues the arq job chain), poll
the report endpoint, and assert the response shape (including that the
internal-only symmetry measurement never leaks into the public report).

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

Usage: python scripts/smoke_test_api_flow.py [path/to/photo.jpg]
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
    photo_path = Path(sys.argv[1]) if len(sys.argv) > 1 else default_photo
    if not photo_path.exists():
        print(f"No photo at {photo_path} — pass a path or populate data/test-photos/.")
        sys.exit(1)

    headers = {"Authorization": f"Bearer {make_test_jwt(settings.supabase_jwt_secret)}"}

    with TestClient(app) as client:
        r = client.post("/analysis-sessions", json={"capture_contexts": ["frontal"]}, headers=headers)
        print("POST /analysis-sessions ->", r.status_code)
        r.raise_for_status()
        body = r.json()
        session_id = body["analysis_session_id"]
        upload = body["uploads"][0]

        put_resp = httpx.put(
            upload["upload_url"], content=photo_path.read_bytes(), headers={"Content-Type": "image/jpeg"}
        )
        print("PUT to presigned URL ->", put_resp.status_code)
        put_resp.raise_for_status()

        r = client.post(
            f"/analysis-sessions/{session_id}/photos/{upload['photo_upload_id']}/complete",
            headers=headers,
        )
        print("POST .../complete ->", r.status_code)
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
        rec_ids = {rec["recommendation_id"] for rec in report["recommendations"]}
        assert {"4.1_beard_shape", "5.1_glasses_frames"} <= rec_ids
        print("\nAll assertions passed.")


if __name__ == "__main__":
    main()
