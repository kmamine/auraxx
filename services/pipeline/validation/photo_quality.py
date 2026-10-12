"""Photo validation gate — runs before landmark extraction.

A hard gate: garbage landmarks silently corrupt every downstream
measurement, so a rejected photo must never reach the extraction stage
(see the architecture plan, section 2, Photo Validation Stage). Checks,
in order: image is readable, resolution is sufficient, image isn't overly
blurry, exactly one face is detectable, and the face reads as
front-facing (see POSE GUARD below).

Uses MediaPipe's Tasks API lightweight face detector (BlazeFace short
range) for the face-count check rather than the full FaceLandmarker —
this stage only needs "how many faces, roughly where," not precise
landmarks, so the cheap model runs first and rejects 0-or-2+-face photos
before paying for the heavier one. Two earlier approaches were tried and
real-environment tested before this one: OpenCV's bundled Haar cascade
(broke — opencv-python-headless doesn't reliably ship the cascade XML
files under `cv2.data.haarcascades`, confirmed empty on a real install)
and the legacy `mp.solutions.face_detection` API (broke — removed
entirely in the installed mediapipe 1.0.0, which only exposes
`mp.tasks`). This version was verified working end-to-end against real
photos.

POSE GUARD: found via direct testing (not theoretical) that
FaceLandmarker doesn't fail on a moderately turned/yawed face — it
*extrapolates* landmarks for the side turned away from the camera,
placing them where they'd sit on a frontal face rather than flagging
uncertainty (confirmed by visually overlaying points on real angled
photos: the far-side temple/cheekbone/jaw points land off the actual
face). Since face_shape/jaw_shape/cheekbone all depend on bilateral
(left-right) distances, an angled photo can silently produce wrong
measurements with no error anywhere. True ~90° profile fails cleanly
("no face detected") — only the moderate-angle middle ground is
dangerous. `_frontality_ratio()` below reuses the same bilateral-distance
idea `services/pipeline/measurements/symmetry.py` uses, but on the exact
three landmark pairs Phase 1's measurements actually depend on
(temple/cheekbone/jaw_corner), specifically to guard what those modules
need rather than compute a generic symmetry score. Only applies to
`capture_context="frontal"` (the default) — a `"profile"` photo is
*supposed* to be turned, so it skips this guard entirely (and skips the
FaceLandmarker call altogether, since that's the only thing it's for).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

from ..landmarks.mediapipe_points import NAMED_INDICES
from ..landmarks.model_cache import get_model_path

MIN_WIDTH_PX = 480
MIN_HEIGHT_PX = 480
# Variance of the Laplacian — a standard, simple blur proxy. Lower means
# blurrier. An initial guess of 80.0 (common folklore threshold for real
# camera photos) produced false positives on a batch of 30 known-sharp
# test images (data/test-photos/, synthetic — see NOTICE.md): scores
# ranged 19.9-581.6, median 85.8, so 80.0 rejected roughly half of them.
# Synthetic/GAN-generated faces read smoother (less sensor noise/texture)
# than real camera photos, which lowers this metric even when genuinely
# in focus. Lowered to sit clearly below that observed range. Since
# validated against 150 real (non-synthetic) photos (data/test-photos/
# aflw2000-3d-sample/, see NOTICE.md): scores ranged 8.3-2910.6, median
# 148.4, with only 4/150 (2.7%) below this threshold — the synthetic-only
# calibration generalizes fine to real photos, no change needed. Still no
# genuinely blurry photos in either sample to confirm the reject path
# itself fires correctly on a real blurry submission — that part of the
# original caveat stands.
MIN_SHARPNESS_VARIANCE = 15.0

_POSE_CHECK_PAIRS = (
    ("temple_left", "temple_right"),
    ("cheekbone_left", "cheekbone_right"),
    ("jaw_corner_left", "jaw_corner_right"),
)
# 1.0 = perfectly symmetric about the midline; toward 0 = one side's
# landmarks have collapsed toward the midline (the extrapolation artifact
# described above). Calibrated against 8 real photos spanning clean
# synthetic frontals (ratio 0.78-0.93) through a confirmed ~30-40° turn
# (0.14) and a photo with hair heavily obscuring one side (0.23) — both
# genuinely unusable for bilateral measurement. 0.25 rejects those two
# while accepting the moderate natural variation real casual photos show
# (0.37-0.77 in this sample). n=8 is thin — revisit with more real
# submitted/rejected photos once available, same caveat as the other
# calibrated thresholds in this file.
MIN_FRONTALITY_RATIO = 0.25


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    rejection_reason: str | None = None


def _frontality_ratio(landmarks) -> float:
    def x_of(name: str) -> float:
        return landmarks[NAMED_INDICES[name]].x

    midline_x = x_of("nose_bridge")
    ratios = []
    for left_name, right_name in _POSE_CHECK_PAIRS:
        left_dist = abs(x_of(left_name) - midline_x)
        right_dist = abs(x_of(right_name) - midline_x)
        lo, hi = sorted((left_dist, right_dist))
        ratios.append(lo / hi if hi else 0.0)
    return sum(ratios) / len(ratios)


def validate_photo(photo_path: Path, capture_context: str = "frontal") -> ValidationResult:
    image = cv2.imread(str(photo_path))
    if image is None:
        return ValidationResult(is_valid=False, rejection_reason="Could not read the uploaded image.")

    height, width = image.shape[:2]
    if width < MIN_WIDTH_PX or height < MIN_HEIGHT_PX:
        return ValidationResult(
            is_valid=False,
            rejection_reason=(
                f"Photo resolution is too low (got {width}x{height}px, need at "
                f"least {MIN_WIDTH_PX}x{MIN_HEIGHT_PX}px). Please retake with a "
                "higher-resolution camera or closer framing."
            ),
        )

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
    if sharpness < MIN_SHARPNESS_VARIANCE:
        return ValidationResult(
            is_valid=False,
            rejection_reason="Photo appears too blurry. Please retake with a steady, in-focus shot.",
        )

    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

    options = vision.FaceDetectorOptions(
        base_options=BaseOptions(model_asset_path=get_model_path("blaze_face_short_range.tflite")),
        min_detection_confidence=0.5,
    )
    with vision.FaceDetector.create_from_options(options) as detector:
        result = detector.detect(mp_image)
    faces = result.detections

    if len(faces) == 0:
        return ValidationResult(
            is_valid=False,
            rejection_reason="No face detected. Please retake with your face clearly visible and well-lit.",
        )
    if len(faces) > 1:
        return ValidationResult(
            is_valid=False,
            rejection_reason="More than one face detected. Please submit a photo of just yourself.",
        )

    if capture_context != "frontal":
        # A profile photo is supposed to be turned — the frontality guard
        # below doesn't apply, and there's no other pose requirement to
        # enforce (see the module docstring's POSE GUARD section).
        return ValidationResult(is_valid=True)

    landmarker_options = vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=get_model_path("face_landmarker.task")),
        num_faces=1,
        min_face_detection_confidence=0.5,
    )
    with vision.FaceLandmarker.create_from_options(landmarker_options) as landmarker:
        landmark_result = landmarker.detect(mp_image)

    if not landmark_result.face_landmarks:
        # Rare: BlazeFace (looser) found a face but FaceLandmarker (stricter)
        # didn't — treat the same as no-face rather than crash downstream.
        return ValidationResult(
            is_valid=False,
            rejection_reason="No face detected. Please retake with your face clearly visible and well-lit.",
        )

    ratio = _frontality_ratio(landmark_result.face_landmarks[0])
    if ratio < MIN_FRONTALITY_RATIO:
        return ValidationResult(
            is_valid=False,
            rejection_reason=(
                "Photo doesn't read as clearly front-facing — face may be turned, "
                "or one side obscured by hair or shadow. Please retake facing the "
                "camera directly, in even lighting."
            ),
        )

    return ValidationResult(is_valid=True)
