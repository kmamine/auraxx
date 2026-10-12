"""Unit tests for Layer A measurement modules (SPEC.md §1-3), calling
each module's compute() directly against synthetic LandmarkSets — no
MediaPipe/OpenCV required. Coordinates are hand-derived to unambiguously
land in a specific classification branch; see inline comments for the
geometry.
"""

from __future__ import annotations

import pytest

from services.pipeline.engine import LANDMARK_SET_INPUT
from services.pipeline.measurements import (
    cheekbone,
    chin,
    ear_shape,
    face_shape,
    forehead_ratio,
    jaw_shape,
    nose_profile,
    symmetry,
)

from .landmark_fixtures import make_landmark_set


def _inputs(landmark_set):
    return {LANDMARK_SET_INPUT: landmark_set}


# --- forehead_ratio (1.2) ---------------------------------------------


def test_forehead_ratio_short():
    ls = make_landmark_set({"forehead_top": (0.50, 0.24)})
    raw, display = forehead_ratio.compute(_inputs(ls))
    assert display["band"] == "short"
    assert raw["ratio"] < 0.165


def test_forehead_ratio_average():
    ls = make_landmark_set({"forehead_top": (0.50, 0.16)})
    raw, display = forehead_ratio.compute(_inputs(ls))
    assert display["band"] == "average"
    assert 0.165 <= raw["ratio"] <= 0.190


def test_forehead_ratio_tall():
    ls = make_landmark_set({"forehead_top": (0.50, -0.05), "chin": (0.50, 0.50)})
    raw, display = forehead_ratio.compute(_inputs(ls))
    assert display["band"] == "tall"
    assert raw["ratio"] > 0.190


# --- jaw_shape (1.3) -----------------------------------------------------


def test_jaw_shape_pointed():
    # Narrow angle at the chin (~19 degrees).
    ls = make_landmark_set(
        {
            "jaw_corner_left": (0.45, 0.65),
            "jaw_corner_right": (0.55, 0.65),
            "chin": (0.50, 0.95),
        }
    )
    raw, display = jaw_shape.compute(_inputs(ls))
    assert display["category"] == "pointed"
    assert raw["jaw_angle_degrees"] < 110


def test_jaw_shape_round():
    # Wide, obtuse angle at the chin (~170 degrees).
    ls = make_landmark_set(
        {
            "jaw_corner_left": (0.15, 0.60),
            "jaw_corner_right": (0.85, 0.60),
            "chin": (0.50, 0.63),
        }
    )
    raw, display = jaw_shape.compute(_inputs(ls))
    assert display["category"] == "round"
    assert raw["jaw_angle_degrees"] >= 130


def test_jaw_shape_square():
    # ~120 degree angle at the chin with jaw width close to cheek width.
    ls = make_landmark_set(
        {
            "jaw_corner_left": (0.30, 0.65),
            "jaw_corner_right": (0.70, 0.65),
            "chin": (0.50, 0.7655),
        }
    )
    raw, display = jaw_shape.compute(_inputs(ls))
    assert display["category"] == "square"
    assert 110 <= raw["jaw_angle_degrees"] < 130
    assert raw["jaw_to_cheek_ratio"] >= 0.9


# --- cheekbone (1.4) -------------------------------------------------------


def test_cheekbone_prominent():
    ls = make_landmark_set({"cheekbone_left": (0.15, 0.45), "cheekbone_right": (0.85, 0.45)})
    raw, display = cheekbone.compute(_inputs(ls))
    assert display["prominence"] == "high and prominent"
    assert display["vertical_position"] == "high (near the eyes)"


def test_cheekbone_subtle():
    ls = make_landmark_set({"cheekbone_left": (0.35, 0.45), "cheekbone_right": (0.65, 0.45)})
    raw, display = cheekbone.compute(_inputs(ls))
    assert display["prominence"] == "subtle"


# --- symmetry (1.5, internal-only) ----------------------------------------


def test_symmetry_low_for_symmetric_face():
    ls = make_landmark_set()  # DEFAULT_POINTS is left/right symmetric
    raw, display = symmetry.compute(_inputs(ls))
    assert raw["band"] == "low"
    assert raw["normalized_displacement"] < 1e-9


def test_symmetry_high_for_asymmetric_jaw():
    ls = make_landmark_set({"jaw_corner_left": (0.10, 0.68)})
    raw, display = symmetry.compute(_inputs(ls))
    assert raw["band"] == "high"
    assert raw["normalized_displacement"] > 0.05


# --- face_shape (1.1) ------------------------------------------------------


def test_face_shape_oblong():
    ls = make_landmark_set(
        {
            "temple_left": (0.29, 0.25),
            "temple_right": (0.71, 0.25),
            "forehead_top": (0.50, 0.00),
            "chin": (0.50, 0.95),
        }
    )
    raw, display = face_shape.compute(_inputs(ls))
    assert display["category"] == "oblong"


def test_face_shape_diamond():
    ls = make_landmark_set({"cheekbone_left": (0.15, 0.45), "cheekbone_right": (0.85, 0.45)})
    raw, display = face_shape.compute(_inputs(ls))
    assert display["category"] == "diamond"


def test_face_shape_square():
    ls = make_landmark_set(
        {
            "temple_left": (0.30, 0.25),
            "temple_right": (0.70, 0.25),
            "cheekbone_left": (0.30, 0.45),
            "cheekbone_right": (0.70, 0.45),
            "jaw_corner_left": (0.30, 0.65),
            "jaw_corner_right": (0.70, 0.65),
            "chin": (0.50, 0.7655),
            "forehead_top": (0.50, 0.40),
        }
    )
    raw, display = face_shape.compute(_inputs(ls))
    assert display["category"] == "square"


def test_face_shape_round():
    ls = make_landmark_set(
        {
            "temple_left": (0.30, 0.25),
            "temple_right": (0.70, 0.25),
            "cheekbone_left": (0.30, 0.45),
            "cheekbone_right": (0.70, 0.45),
            "jaw_corner_left": (0.31, 0.62),
            "jaw_corner_right": (0.69, 0.62),
            "chin": (0.50, 0.66),
            "forehead_top": (0.50, 0.30),
        }
    )
    raw, display = face_shape.compute(_inputs(ls))
    assert display["category"] == "round"


# --- chin (1.7) ------------------------------------------------------------


def test_chin_width_narrow():
    # chin_width=0.08, cheek_width=0.44 -> ratio 0.182, well under 0.31.
    ls = make_landmark_set({"chin_left": (0.46, 0.85), "chin_right": (0.54, 0.85)})
    raw, display = chin.compute(_inputs(ls))
    assert display["width"] == "narrow"
    assert raw["width_ratio"] < 0.31


def test_chin_width_average():
    # Default fixture: chin_width=0.14, cheek_width=0.44 -> ratio ~0.318.
    ls = make_landmark_set()
    raw, display = chin.compute(_inputs(ls))
    assert display["width"] == "average"
    assert 0.31 <= raw["width_ratio"] <= 0.34


def test_chin_width_wide():
    # chin_width=0.20, cheek_width=0.44 -> ratio ~0.455, well over 0.34.
    ls = make_landmark_set({"chin_left": (0.40, 0.85), "chin_right": (0.60, 0.85)})
    raw, display = chin.compute(_inputs(ls))
    assert display["width"] == "wide"
    assert raw["width_ratio"] > 0.34


def test_chin_projection_not_assessed_without_profile_photo():
    ls = make_landmark_set()  # no profile_* points at all
    raw, display = chin.compute(_inputs(ls))
    assert raw["has_profile_data"] is False
    assert display["projection"] == "not assessed (no profile photo provided)"


def test_chin_projection_weaker():
    ls = make_landmark_set(
        {
            "profile_forehead_top": (0.50, 0.05),
            "profile_nose_bridge": (0.50, 0.30),
            "profile_nose_tip": (0.60, 0.45),
            "profile_chin": (0.52, 0.85),
        }
    )
    raw, display = chin.compute(_inputs(ls))
    assert display["projection"] == "weaker projection"
    assert raw["projection_ratio"] < 0.3


def test_chin_projection_average():
    ls = make_landmark_set(
        {
            "profile_forehead_top": (0.50, 0.05),
            "profile_nose_bridge": (0.50, 0.30),
            "profile_nose_tip": (0.60, 0.45),
            "profile_chin": (0.58, 0.85),
        }
    )
    raw, display = chin.compute(_inputs(ls))
    assert display["projection"] == "average projection"
    assert 0.3 <= raw["projection_ratio"] <= 0.7


def test_chin_projection_strong():
    ls = make_landmark_set(
        {
            "profile_forehead_top": (0.50, 0.05),
            "profile_nose_bridge": (0.50, 0.30),
            "profile_nose_tip": (0.60, 0.45),
            "profile_chin": (0.70, 0.85),
        }
    )
    raw, display = chin.compute(_inputs(ls))
    assert display["projection"] == "strong projection"
    assert raw["projection_ratio"] > 0.7


# --- nose_profile (1.8) -----------------------------------------------------


def test_nose_profile_not_assessed_without_profile_photo():
    ls = make_landmark_set()  # no profile_* points at all
    raw, display = nose_profile.compute(_inputs(ls))
    assert raw["has_profile_data"] is False
    assert display["category"] == "not assessed (no profile photo provided)"


def test_nose_profile_curved_bridge():
    ls = make_landmark_set(
        {
            "profile_forehead_top": (0.50, 0.05),
            "profile_nose_bridge": (0.50, 0.30),
            "profile_nose_tip": (0.60, 0.45),
        }
    )
    raw, display = nose_profile.compute(_inputs(ls))
    assert display["category"] == "curved bridge"
    assert raw["angle_degrees"] < 160


def test_nose_profile_straighter_bridge():
    ls = make_landmark_set(
        {
            "profile_forehead_top": (0.50, 0.05),
            "profile_nose_bridge": (0.50, 0.30),
            "profile_nose_tip": (0.52, 0.55),
        }
    )
    raw, display = nose_profile.compute(_inputs(ls))
    assert display["category"] == "straighter bridge"
    assert raw["angle_degrees"] >= 160


# --- ear_shape (1.6, honest stub) -------------------------------------------


def test_ear_shape_stub_raises():
    """Documents the intentional capability gap (see ear_shape.py's
    docstring) rather than silently returning a fabricated value — the
    registry (not this module) is what's responsible for not letting this
    crash a whole report, see test_engine.py's fault-tolerance tests."""
    ls = make_landmark_set()
    with pytest.raises(NotImplementedError):
        ear_shape.compute(_inputs(ls))
