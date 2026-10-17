"""S3-compatible object storage (MinIO for local dev, S3/R2 in production).

Raw photo bytes never transit the API server — the client uploads
directly to a short-TTL presigned URL, and workers download directly for
processing (see the architecture plan, section 1 and section 2).
"""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import boto3
from botocore.client import Config

from .config import get_settings

UPLOAD_URL_EXPIRY_SECONDS = 300
MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20MB -- generous for a real phone photo


def _client(endpoint_url: str | None = None):
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=endpoint_url or settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name=settings.s3_region,
        config=Config(signature_version="s3v4"),
    )


def build_object_key(analysis_session_id: uuid.UUID, capture_context: str) -> str:
    return f"{analysis_session_id}/{capture_context}/{uuid.uuid4()}.jpg"


def generate_presigned_upload_post(object_key: str) -> dict[str, Any]:
    """Signed with s3_public_endpoint_url (see config.py) — this is
    followed by the browser directly, never by the API/worker themselves,
    so it must use a hostname the browser can resolve, not the
    docker-internal one the containers use for their own S3 access.

    Presigned POST, not a plain presigned PUT: a PUT URL has no way to
    bound upload size — S3/MinIO accepts however many bytes the client
    sends. POST's Content-Length-Range condition is enforced by S3/MinIO
    itself before the bytes are stored, closing a real CSO finding (an
    authenticated user could otherwise upload an arbitrarily large file
    to their own presigned key — storage-cost abuse, not stopped until
    the worker later fails to decode it as a reasonable image).
    Returns boto3's {"url": ..., "fields": {...}} — the client must POST
    multipart/form-data with exactly these fields plus the file itself.
    """
    settings = get_settings()
    public_client = _client(settings.s3_public_endpoint_url)
    return public_client.generate_presigned_post(
        Bucket=settings.s3_bucket,
        Key=object_key,
        Conditions=[["content-length-range", 1, MAX_UPLOAD_BYTES]],
        ExpiresIn=UPLOAD_URL_EXPIRY_SECONDS,
    )


def download_to_path(object_key: str, destination: Path) -> None:
    settings = get_settings()
    _client().download_file(settings.s3_bucket, object_key, str(destination))


def delete_object(object_key: str) -> None:
    """Used by workers/retention.py's purge job. S3's delete_object is a
    no-op (not an error) if the key is already gone — safe to call twice."""
    settings = get_settings()
    _client().delete_object(Bucket=settings.s3_bucket, Key=object_key)


def ensure_bucket_exists() -> None:
    """Dev convenience so `docker compose up` is enough to get a working
    local stack. Production should provision the bucket via infra tooling
    (e.g. Terraform), not have the app create it on the fly."""
    settings = get_settings()
    client = _client()
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except Exception:  # noqa: BLE001 — bucket-missing vs. transient error
        # both handled the same way (create-or-noop) for local dev
        client.create_bucket(Bucket=settings.s3_bucket)
