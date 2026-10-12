"""Synthetic LandmarkSet builder for unit-testing measurement modules
without MediaPipe/OpenCV. Coordinates are hand-derived (not from a real
photo) — see each test's comments for the geometry behind specific
override values.
"""

from __future__ import annotations

from services.pipeline.landmarks.types import LandmarkSet, Point2D, SkinPatchStats
from services.pipeline.measurements._geometry import distance

# A neutral baseline skin reading (no redness/pigmentation/texture
# anomalies) -- individual tests override only the patches relevant to
# what they're exercising, same pattern as DEFAULT_POINTS below.
DEFAULT_SKIN_SAMPLES: dict[str, tuple[float, float, float, float]] = {
    # name: (mean_l, mean_a, mean_b, texture_variance)
    "forehead": (60.0, 8.0, 15.0, 20.0),
    "cheek_left": (58.0, 10.0, 16.0, 18.0),
    "cheek_right": (58.0, 10.0, 16.0, 18.0),
    "under_eye_left": (56.0, 9.0, 14.0, 15.0),
    "under_eye_right": (56.0, 9.0, 14.0, 15.0),
    "chin": (57.0, 9.0, 15.0, 20.0),
    "hair": (35.0, 8.0, 15.0, 130.0),
    "iris_left": (30.0, 5.0, 10.0, 10.0),
    "iris_right": (30.0, 5.0, 10.0, 10.0),
}

# A generic, left/right-symmetric baseline face. Individual tests override
# only the points relevant to what they're exercising.
DEFAULT_POINTS: dict[str, tuple[float, float]] = {
    "forehead_top": (0.50, 0.05),
    "brow_left": (0.40, 0.28),
    "brow_right": (0.60, 0.28),
    "eye_outer_left": (0.34, 0.30),
    "eye_outer_right": (0.66, 0.30),
    "eye_inner_left": (0.46, 0.30),
    "eye_inner_right": (0.54, 0.30),
    "nose_bridge": (0.50, 0.30),
    "nose_tip": (0.50, 0.45),
    "temple_left": (0.30, 0.25),
    "temple_right": (0.70, 0.25),
    "cheekbone_left": (0.28, 0.45),
    "cheekbone_right": (0.72, 0.45),
    "jaw_corner_left": (0.33, 0.68),
    "jaw_corner_right": (0.67, 0.68),
    "chin": (0.50, 0.85),
    "chin_left": (0.43, 0.85),
    "chin_right": (0.57, 0.85),
    "mouth_corner_left": (0.43, 0.60),
    "mouth_corner_right": (0.57, 0.60),
}


def make_landmark_set(
    overrides: dict[str, tuple[float, float]] | None = None,
    skin_overrides: dict[str, tuple[float, float, float, float]] | None = None,
) -> LandmarkSet:
    raw = dict(DEFAULT_POINTS)
    raw.update(overrides or {})
    points = {name: Point2D(x=x, y=y) for name, (x, y) in raw.items()}

    raw_skin = dict(DEFAULT_SKIN_SAMPLES)
    raw_skin.update(skin_overrides or {})
    skin_samples = {
        name: SkinPatchStats(mean_l=l, mean_a=a, mean_b=b, texture_variance=tv)
        for name, (l, a, b, tv) in raw_skin.items()
    }

    return LandmarkSet(
        points=points,
        face_width_reference=distance(points["cheekbone_left"], points["cheekbone_right"]),
        extraction_model="synthetic-test-fixture",
        extraction_model_version="0",
        skin_samples=skin_samples,
    )
