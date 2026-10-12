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

PROFILE PHOTO: only midline points (forehead_top, nose_bridge, nose_tip,
chin — prefixed `profile_`) are extracted from it, never bilateral ones.
Confirmed via direct testing (overlaying extracted points on real turned
photos) that FaceLandmarker doesn't fail on a turned face — it
*extrapolates* landmarks for the side turned away from the camera rather
than flagging uncertainty, so a bilateral measurement from a profile shot
would silently be wrong. Also confirmed: a true ~90° profile fails
outright ("no face detected") — FaceLandmarker is fundamentally a
frontal-oriented model, so in practice "profile photo" here means a
strong 3/4 turn, not a true side-on shot. See
services/pipeline/measurements/chin.py and nose_profile.py for what
consumes these.

SKIN PATCHES (SPEC §2): a small square pixel patch around each
`SKIN_SAMPLE_INDICES` point (forehead, cheek_left/right, under_eye_left/
right, chin — see mediapipe_points.py's CALIBRATION STATUS for how these
were picked), sized relative to the detected face's own pixel width (not
a fixed pixel count) so it scales with how close/far the subject is in
frame. Converted to CIELAB (OpenCV's 8-bit encoding: L in [0,255] scales
to L* in [0,100]; a/b in [0,255] offset by 128 to approximate [-128,127])
and averaged per patch, plus a grayscale Laplacian-variance texture
score per patch (same technique services/pipeline/validation/
photo_quality.py already uses for blur detection, applied here to local
skin roughness instead). This keeps the §2 measurement modules
themselves pure-math consumers of precomputed floats, same architecture
as Phase 1/2's geometry modules — see services/pipeline/landmarks/
types.py's SkinPatchStats docstring. No hair/eye/lip segmentation mask
is built; patch *centers* were chosen (and visually verified) to sit on
open skin with clearance from those features instead — a landmark-
anchored simplification of SPEC 2.1's "mask out hair/eyes/lips", in the
same spirit as forehead_top standing in for a true hairline landmark.
"""

from __future__ import annotations

import math
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

from .mediapipe_points import CHEEKBONE_LEFT, CHEEKBONE_RIGHT, NAMED_INDICES, SKIN_SAMPLE_INDICES
from .model_cache import get_model_path
from .types import LandmarkSet, Point2D, SkinPatchStats

_PROFILE_POINT_NAMES = ("forehead_top", "nose_bridge", "nose_tip", "chin")

# Patch half-width as a fraction of the detected face's pixel width
# (cheekbone-to-cheekbone) — small enough to stay clear of eyes/nose/
# mouth given the verified anchor points, big enough to average out
# single-pixel noise. Floor of 3px so this doesn't degenerate to nothing
# on a very small/low-res crop.
_SKIN_PATCH_FACE_WIDTH_FRACTION = 0.05
_SKIN_PATCH_MIN_HALF_SIZE_PX = 3


def _detect(image_path: Path):
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Could not read image at {image_path}")
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

    options = vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=get_model_path("face_landmarker.task")),
        num_faces=1,
        min_face_detection_confidence=0.5,
    )
    with vision.FaceLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(mp_image)
    landmarks = result.face_landmarks[0] if result.face_landmarks else None
    return landmarks, image


def _sample_skin_patches(image, landmarks) -> dict[str, SkinPatchStats]:
    height, width = image.shape[:2]
    cheek_width_px = math.hypot(
        (landmarks[CHEEKBONE_RIGHT].x - landmarks[CHEEKBONE_LEFT].x) * width,
        (landmarks[CHEEKBONE_RIGHT].y - landmarks[CHEEKBONE_LEFT].y) * height,
    )
    half_size = max(_SKIN_PATCH_MIN_HALF_SIZE_PX, int(_SKIN_PATCH_FACE_WIDTH_FRACTION * cheek_width_px))

    lab_image = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    samples: dict[str, SkinPatchStats] = {}
    for name, idx in SKIN_SAMPLE_INDICES.items():
        cx, cy = int(landmarks[idx].x * width), int(landmarks[idx].y * height)
        x0, x1 = max(0, cx - half_size), min(width, cx + half_size)
        y0, y1 = max(0, cy - half_size), min(height, cy + half_size)
        if x1 <= x0 or y1 <= y0:
            continue  # patch center fell outside the frame -- skip rather than fabricate

        lab_patch = lab_image[y0:y1, x0:x1]
        gray_patch = gray_image[y0:y1, x0:x1]
        samples[name] = SkinPatchStats(
            mean_l=float(lab_patch[:, :, 0].mean()) * (100.0 / 255.0),
            mean_a=float(lab_patch[:, :, 1].mean()) - 128.0,
            mean_b=float(lab_patch[:, :, 2].mean()) - 128.0,
            texture_variance=float(cv2.Laplacian(gray_patch, cv2.CV_64F).var()),
        )
    return samples


def extract_landmark_set(
    frontal_photo_path: Path,
    profile_photo_path: Path | None = None,
) -> LandmarkSet:
    landmarks, image = _detect(frontal_photo_path)
    if landmarks is None:
        raise ValueError("No face detected in the submitted photo")

    points = {name: Point2D(x=landmarks[i].x, y=landmarks[i].y) for name, i in NAMED_INDICES.items()}
    skin_samples = _sample_skin_patches(image, landmarks)

    if profile_photo_path is not None:
        profile_landmarks, _ = _detect(profile_photo_path)
        if profile_landmarks is None:
            raise ValueError("No face detected in the submitted profile photo")
        for name in _PROFILE_POINT_NAMES:
            i = NAMED_INDICES[name]
            points[f"profile_{name}"] = Point2D(x=profile_landmarks[i].x, y=profile_landmarks[i].y)

    face_width_reference = _distance(points["cheekbone_left"], points["cheekbone_right"])

    return LandmarkSet(
        points=points,
        face_width_reference=face_width_reference,
        extraction_model="mediapipe-face-landmarker",
        extraction_model_version=mp.__version__,
        has_profile_view=profile_photo_path is not None,
        skin_samples=skin_samples,
    )


def _distance(a: Point2D, b: Point2D) -> float:
    return ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
