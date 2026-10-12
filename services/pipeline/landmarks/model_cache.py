"""Downloads and locally caches MediaPipe Tasks model assets.

Model files (multi-MB binaries) aren't vendored into the repo — this
downloads each one once into a local cache directory on first use and
reuses it after that. For production, prefer pre-fetching during the
Docker image build (see apps/api/Dockerfile) so container startup
doesn't depend on outbound network access; this lazy-download path still
serves as the fallback either way, since it no-ops once the file exists.
"""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

_DEFAULT_CACHE_DIR = Path(
    os.environ.get(
        "MEDIAPIPE_MODEL_CACHE_DIR",
        str(Path.home() / ".cache" / "facial-analysis" / "mediapipe-models"),
    )
)

# Verified reachable (HTTP 200) directly against Google's public model
# storage — see the architecture plan's Phase 1 calibration notes for how
# these were confirmed.
_MODEL_URLS = {
    "face_landmarker.task": (
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
        "face_landmarker/float16/latest/face_landmarker.task"
    ),
    "blaze_face_short_range.tflite": (
        "https://storage.googleapis.com/mediapipe-models/face_detector/"
        "blaze_face_short_range/float16/latest/blaze_face_short_range.tflite"
    ),
}


def get_model_path(model_name: str) -> str:
    if model_name not in _MODEL_URLS:
        raise ValueError(f"Unknown model asset '{model_name}'")

    _DEFAULT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    target = _DEFAULT_CACHE_DIR / model_name
    if not target.exists():
        urllib.request.urlretrieve(_MODEL_URLS[model_name], target)
    return str(target)
