"""Unit tests for the §6.1-support and §3.1/§6.1b measurement modules
(hair color, eye color, the real hair-density signal, expression
coaching, and the honest 6.3 age-bracket stub) — same synthetic-fixture
pattern as test_measurements.py/test_skin_measurements.py.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from services.pipeline.engine import LANDMARK_SET_INPUT
from services.pipeline.measurements import age_bracket, expression_coaching, eye_color, hair_color, hair_density

from .landmark_fixtures import make_landmark_set


def _inputs(landmark_set):
    return {LANDMARK_SET_INPUT: landmark_set}


# --- hair_color (2.8) -------------------------------------------------------


def test_hair_color_not_assessed_without_hair_data():
    ls = make_landmark_set()
    ls = replace(ls, skin_samples={k: v for k, v in ls.skin_samples.items() if k != "hair"})
    raw, display = hair_color.compute(_inputs(ls))
    assert raw["has_hair_data"] is False
    assert display["color"] == "not assessed (no hair data)"


@pytest.mark.parametrize(
    "lab,expected",
    [
        ((20.0, 5.0, 8.0, 100.0), "black"),
        ((32.0, 8.0, 10.0, 100.0), "dark brown"),
        ((47.0, 8.0, 10.0, 100.0), "brown"),
        ((62.0, 8.0, 10.0, 100.0), "light brown"),
        ((75.0, 10.0, 20.0, 100.0), "blonde"),
        ((85.0, 3.0, 5.0, 100.0), "gray/white"),
        ((45.0, 22.0, 15.0, 100.0), "red/auburn"),
    ],
)
def test_hair_color_bands(lab, expected):
    ls = make_landmark_set(skin_overrides={"hair": lab})
    raw, display = hair_color.compute(_inputs(ls))
    assert display["color"] == expected


# --- eye_color (2.9) ---------------------------------------------------------


def test_eye_color_not_assessed_without_eye_data():
    ls = make_landmark_set()
    ls = replace(ls, skin_samples={k: v for k, v in ls.skin_samples.items() if "iris" not in k})
    raw, display = eye_color.compute(_inputs(ls))
    assert raw["has_eye_data"] is False
    assert display["color"] == "not assessed (no eye data)"


@pytest.mark.parametrize(
    "lab,expected",
    [
        ((40.0, 0.0, -10.0, 10.0), "blue"),
        ((40.0, 2.0, 2.0, 10.0), "gray"),
        ((35.0, 1.0, 8.0, 10.0), "green"),
        ((30.0, 5.0, 8.0, 10.0), "hazel"),
        ((25.0, 8.0, 15.0, 10.0), "brown"),
        # Dark + desaturated (small-patch pupil-edge contamination) must
        # fall through to "brown", not be misread as "gray" -- see the
        # module's calibration note for the real bug this fixes.
        ((15.0, 1.0, 1.0, 10.0), "brown"),
    ],
)
def test_eye_color_bands(lab, expected):
    ls = make_landmark_set(skin_overrides={"iris_left": lab, "iris_right": lab})
    raw, display = eye_color.compute(_inputs(ls))
    assert display["color"] == expected


# --- hair_density (3.1, real signal) -----------------------------------------


def test_hair_density_not_assessed_without_hair_data():
    ls = make_landmark_set()
    ls = replace(ls, skin_samples={k: v for k, v in ls.skin_samples.items() if k != "hair"})
    raw, display = hair_density.compute(_inputs(ls))
    assert raw["has_hair_data"] is False
    assert raw["curl_assessed"] is False
    assert display["density"] == "not assessed (no hair data)"


def test_hair_density_bands():
    ls = make_landmark_set(skin_overrides={"hair": (35.0, 8.0, 15.0, 40.0)})
    raw, display = hair_density.compute(_inputs(ls))
    assert display["density"] == "fine/thin-reading"
    assert raw["curl_assessed"] is False

    ls = make_landmark_set(skin_overrides={"hair": (35.0, 8.0, 15.0, 130.0)})
    _, display = hair_density.compute(_inputs(ls))
    assert display["density"] == "medium"

    ls = make_landmark_set(skin_overrides={"hair": (35.0, 8.0, 15.0, 250.0)})
    _, display = hair_density.compute(_inputs(ls))
    assert display["density"] == "thick/dense-reading"


# --- expression_coaching (6.1b) ----------------------------------------------


def test_expression_coaching_relaxed_no_notes():
    ls = make_landmark_set(
        overrides={
            "brow_left": (0.40, 0.20),
            "brow_right": (0.60, 0.20),
            "mouth_corner_left": (0.43, 0.52),
            "mouth_corner_right": (0.57, 0.52),
        }
    )
    raw, display = expression_coaching.compute(_inputs(ls))
    assert raw["notes"] == []
    assert display["finding"] == "Your expression reads relaxed and open in this shot."


def test_expression_coaching_furrowed_brow_note():
    # Default fixture geometry already reads as furrowed -- see the
    # module's own calibration note for the real numbers behind this.
    ls = make_landmark_set()
    raw, display = expression_coaching.compute(_inputs(ls))
    assert raw["furrow_ratio"] < 0.17
    assert any("furrowed" in note for note in raw["notes"])


def test_expression_coaching_asymmetric_mouth_note():
    ls = make_landmark_set(
        overrides={"mouth_corner_left": (0.43, 0.60), "mouth_corner_right": (0.57, 0.63)}
    )
    raw, display = expression_coaching.compute(_inputs(ls))
    assert raw["asymmetry_ratio"] > 0.03
    assert any("asymmetric" in note for note in raw["notes"])


# --- age_bracket (6.3, honest stub) ------------------------------------------


def test_age_bracket_stub_raises():
    ls = make_landmark_set()
    with pytest.raises(NotImplementedError):
        age_bracket.compute(_inputs(ls))
