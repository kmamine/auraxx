"""Unit tests for SPEC.md §2 skin-analysis measurement modules, calling
each module's compute() directly against synthetic LandmarkSets with
overridden skin_samples — no MediaPipe/OpenCV required, same pattern as
test_measurements.py. See landmark_fixtures.DEFAULT_SKIN_SAMPLES for the
neutral baseline every test overrides from.
"""

from __future__ import annotations

from dataclasses import replace

from services.pipeline.engine import LANDMARK_SET_INPUT
from services.pipeline.measurements import acne, hyperpigmentation, redness, skin_texture, skin_tone, under_eye

from .landmark_fixtures import make_landmark_set


def _inputs(landmark_set):
    return {LANDMARK_SET_INPUT: landmark_set}


# --- skin_tone (2.1) --------------------------------------------------------


def test_skin_tone_not_assessed_without_skin_data():
    ls = replace(make_landmark_set(), skin_samples={})  # simulate a pre-skin-samples LandmarkSet
    raw, display = skin_tone.compute(_inputs(ls))
    assert raw["has_skin_data"] is False
    assert display["tone"] == "not assessed (no skin data)"


def test_skin_tone_medium_neutral_for_baseline():
    ls = make_landmark_set()  # DEFAULT_SKIN_SAMPLES: L~58.7, a~9.3, b~15.3 -> warmth ~24.7
    raw, display = skin_tone.compute(_inputs(ls))
    assert display["tone"] == "medium"
    assert display["undertone"] == "neutral"


def test_skin_tone_deep_and_warm():
    ls = make_landmark_set(
        skin_overrides={
            "forehead": (38.0, 14.0, 20.0, 20.0),
            "cheek_left": (36.0, 15.0, 21.0, 18.0),
            "cheek_right": (36.0, 15.0, 21.0, 18.0),
        }
    )
    raw, display = skin_tone.compute(_inputs(ls))
    assert display["tone"] == "deep"
    assert display["undertone"] == "warm"


def test_skin_tone_light_and_cool():
    ls = make_landmark_set(
        skin_overrides={
            "forehead": (80.0, 2.0, 4.0, 20.0),
            "cheek_left": (78.0, 3.0, 5.0, 18.0),
            "cheek_right": (78.0, 3.0, 5.0, 18.0),
        }
    )
    raw, display = skin_tone.compute(_inputs(ls))
    assert display["tone"] == "light"
    assert display["undertone"] == "cool"


# --- redness (2.4) -----------------------------------------------------------


def test_redness_minimal_for_baseline():
    ls = make_landmark_set()  # cheek a*(10) - forehead a*(8) = 2 -> minimal
    raw, display = redness.compute(_inputs(ls))
    assert display["severity"] == "minimal"
    assert "note" not in display


def test_redness_notable_with_note():
    ls = make_landmark_set(skin_overrides={"cheek_left": (58.0, 25.0, 16.0, 18.0), "cheek_right": (58.0, 25.0, 16.0, 18.0)})
    raw, display = redness.compute(_inputs(ls))
    assert display["severity"] == "notable"
    assert "note" in display


# --- hyperpigmentation (2.3) -------------------------------------------------


def test_hyperpigmentation_none_for_baseline():
    ls = make_landmark_set()
    raw, display = hyperpigmentation.compute(_inputs(ls))
    assert display["severity"] == "none"


def test_hyperpigmentation_notable_dark_patch():
    ls = make_landmark_set(skin_overrides={"cheek_left": (25.0, 10.0, 16.0, 18.0)})
    raw, display = hyperpigmentation.compute(_inputs(ls))
    assert display["severity"] == "notable"
    assert raw["region"] == "cheek_left"
    assert "note" in display


# --- skin_texture (2.5) -------------------------------------------------------


def test_skin_texture_smooth_for_baseline():
    ls = make_landmark_set()  # texture_variance ~18-20 -> smooth
    raw, display = skin_texture.compute(_inputs(ls))
    assert display["texture"] == "smooth"


def test_skin_texture_more_visible_for_high_variance():
    ls = make_landmark_set(
        skin_overrides={
            "forehead": (60.0, 8.0, 15.0, 80.0),
            "cheek_left": (58.0, 10.0, 16.0, 80.0),
            "cheek_right": (58.0, 10.0, 16.0, 80.0),
        }
    )
    raw, display = skin_texture.compute(_inputs(ls))
    assert display["texture"] == "more visible texture/pores"


# --- under_eye (2.6) -----------------------------------------------------------


def test_under_eye_minimal_for_baseline():
    ls = make_landmark_set()  # cheek L*(58) - under_eye L*(56) = 2 -> minimal
    raw, display = under_eye.compute(_inputs(ls))
    assert display["category"] == "minimal"
    assert raw["puffiness_assessed"] is False


def test_under_eye_noticeable_dark_circles():
    ls = make_landmark_set(skin_overrides={"under_eye_left": (45.0, 9.0, 14.0, 15.0), "under_eye_right": (45.0, 9.0, 14.0, 15.0)})
    raw, display = under_eye.compute(_inputs(ls))
    assert display["category"] == "noticeable dark circles"
    assert "note" in display


# --- acne (2.2) -----------------------------------------------------------------


def test_acne_none_for_baseline():
    ls = make_landmark_set()
    raw, display = acne.compute(_inputs(ls))
    assert display["severity"] == "none"


def test_acne_notable_for_red_and_rough_patch():
    ls = make_landmark_set(skin_overrides={"chin": (57.0, 60.0, 15.0, 300.0)})
    raw, display = acne.compute(_inputs(ls))
    assert display["severity"] == "notable"
    assert raw["region"] == "chin"
    assert "note" in display
