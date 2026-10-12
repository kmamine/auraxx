"""Landmark extraction via MediaPipe's Tasks API (FaceLandmarker).

Not imported by services/pipeline/landmarks/__init__.py, so that package
stays importable (for the plain LandmarkSet/Point2D dataclasses) without
pulling in mediapipe/opencv — see services/pipeline/measurements/_geometry.py,
which is unit-tested with synthetic landmarks and has no CV dependency.

Note: an earlier version of this module targeted the legacy
`mp.solutions.face_mesh` API on the assumption it was still available in
mediapipe>=0.10 for backward compatibility. Real-environment testing
(installed mediapipe 1.0.0) showed `mp.solutions` no longer exists at
all — only `mp.tasks` (this module) is available. Verified working
end-to-end against real photos before landing this version.
"""

from __future__ import annotations

from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

from .mediapipe_points import NAMED_INDICES
from .model_cache import get_model_path
from .types import LandmarkSet, Point2D


def extract_landmark_set(
    frontal_photo_path: Path,
    profile_photo_path: Path | None = None,
) -> LandmarkSet:
    image = cv2.imread(str(frontal_photo_path))
    if image is None:
        raise ValueError(f"Could not read image at {frontal_photo_path}")
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

    options = vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=get_model_path("face_landmarker.task")),
        num_faces=1,
        min_face_detection_confidence=0.5,
    )
    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(mp_image)

    if not result.face_landmarks:
        raise ValueError("No face detected in the submitted photo")

    landmarks = result.face_landmarks[0]  # list of NormalizedLandmark, 468 base points (+10 iris)
    points = {
        name: Point2D(x=landmarks[i].x, y=landmarks[i].y)
        for name, i in NAMED_INDICES.items()
    }

    face_width_reference = _distance(points["cheekbone_left"], points["cheekbone_right"])

    return LandmarkSet(
        points=points,
        face_width_reference=face_width_reference,
        extraction_model="mediapipe-face-landmarker",
        extraction_model_version=mp.__version__,
        has_profile_view=profile_photo_path is not None,
    )


def _distance(a: Point2D, b: Point2D) -> float:
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
