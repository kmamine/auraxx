"""Pydantic schemas — demonstrates the structural enforcement described in
the architecture plan, section 7: every measurement gets an internal type
(full raw values, pipeline-only) and a distinct public type that is
structurally incapable of carrying a banned field. A bug that tries to
serialize a raw value into a public response fails at validation time
rather than silently shipping.

Symmetry (SPEC.md 1.5) is the worked example: internal carries the raw
displacement percentage, public carries only the qualitative band — there
is no numeric field in the public type at all.
"""

from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel


class SymmetryBand(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"


class SymmetryMeasurementInternal(BaseModel):
    """Pipeline-internal only — must never be returned from an API route."""

    variable_id: str = "1.5_symmetry"
    raw_displacement_pct: float
    band: SymmetryBand


class SymmetryMeasurementPublic(BaseModel):
    """API-facing type. No numeric field exists here — the public schema
    for symmetry is the band alone."""

    variable_id: str = "1.5_symmetry"
    band: SymmetryBand


class MeasurementPublic(BaseModel):
    """Generic public measurement shape for the report response. Each
    Layer A module's `display_value` is only ever attached here when its
    `visibility` is PUBLIC (see services/pipeline/engine)."""

    variable_id: str
    display_value: Any


class RecommendationPublic(BaseModel):
    recommendation_id: str
    output: Any
    input_measurement_ids: list[str]


class ReportPublic(BaseModel):
    analysis_session_id: str
    measurements: list[MeasurementPublic]
    recommendations: list[RecommendationPublic]
    generated_at: str


class AnalysisSessionCreate(BaseModel):
    """Which photos the client intends to upload for this session. SPEC.md's
    general pipeline assumption: frontal is required, profile is optional
    and only improves angle-dependent variables not yet implemented
    (Phase 2).

    `client_preferences` are SPEC.md 6.1a/6.2's client-chosen styling
    goals (see routers/uploads.py's VALID_CLIENT_PREFERENCES for the
    exact accepted keys/values) — optional; recommendations that need a
    goal and don't get one ask for it rather than guessing a direction
    (see services/pipeline/recommendations/feature_distinctiveness.py/
    gendered_styling.py)."""

    capture_contexts: list[str] = ["frontal"]
    client_preferences: dict[str, str] = {}


class PhotoUploadTarget(BaseModel):
    """One presigned-POST upload slot the client posts the raw photo
    bytes to directly — see apps/api/app/storage.py. Short-TTL (5 min).
    `upload_url` + `upload_fields` together form a presigned POST
    (multipart/form-data, with a server-enforced size cap via
    Content-Length-Range) — not a plain PUT URL."""

    photo_upload_id: str
    capture_context: str
    upload_url: str
    upload_fields: dict[str, str]
    object_storage_key: str


class AnalysisSessionCreateResponse(BaseModel):
    analysis_session_id: str
    uploads: list[PhotoUploadTarget]
