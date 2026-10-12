"""Photo validation gate — runs before landmark extraction.

A hard gate: garbage landmarks silently corrupt every downstream
measurement, so a rejected photo must never reach the extraction stage
(see the architecture plan, section 2, Photo Validation Stage). Checks,
in order: image is readable, resolution is sufficient, image isn't overly
blurry, and exactly one face is detectable.

Uses MediaPipe's Tasks API lightweight face detector (BlazeFace short
range) for the face-count check rather than the full FaceLandmarker —
this stage only needs "how many faces, roughly where," not precise
landmarks. Two earlier approaches were tried and real-environment tested
before this one: OpenCV's bundled Haar cascade (broke — opencv-python-headless
doesn't reliably ship the cascade XML files under `cv2.data.haarcascades`,
confirmed empty on a real install) and the legacy `mp.solutions.face_detection`
API (broke — removed entirely in the installed mediapipe 1.0.0, which only
exposes `mp.tasks`). This version was verified working end-to-end against
real photos.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision
from mediapipe.tasks.python.core.base_options import BaseOptions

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
# in focus. Lowered to sit clearly below that observed range. Still not
# calibrated against real *blurry* photos (this sample had none to test
# against) — revisit with real submitted/rejected photos once available.
MIN_SHARPNESS_VARIANCE = 15.0


@dataclass(frozen=True)
class ValidationResult:
    is_valid: bool
    rejection_reason: str | None = None


def validate_photo(photo_path: Path) -> ValidationResult:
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

    return ValidationResult(is_valid=True)
