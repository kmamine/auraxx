"""Unit tests for Layer A measurement modules (SPEC.md §1-3), calling
each module's compute() directly against synthetic LandmarkSets — no
MediaPipe/OpenCV required. Coordinates are hand-derived to unambiguously
land in a specific classification branch; see inline comments for the
geometry.
"""

from __future__ import annotations

from services.pipeline.engine import LANDMARK_SET_INPUT
from services.pipeline.measurements import cheekbone, face_shape, forehead_ratio, jaw_shape, symmetry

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
