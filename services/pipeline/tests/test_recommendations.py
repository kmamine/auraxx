"""Unit tests for Layer B recommendation modules (SPEC.md §4-6), calling
compute() directly with synthetic measurement dicts — no LandmarkSet or
CV dependency needed, matching the design goal in the architecture plan
(Layer B is unit-testable independent of the CV pipeline)."""

from __future__ import annotations

from services.pipeline.recommendations import beard, glasses


def test_beard_round_jaw_no_notes_for_neutral_inputs():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "3.1_hair_density": {"density": "medium"},
    }
    result = beard.compute(inputs)
    assert "squared-off" in result["beard_shape"]
    assert result["notes"] == []


def test_beard_notes_appear_for_thin_hair_and_asymmetry():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "tapered"},
        "1.5_symmetry": {"band": "high"},
        "3.1_hair_density": {"density": "thin"},
    }
    result = beard.compute(inputs)
    assert len(result["notes"]) == 2


def test_glasses_round_face_gets_angular_frames():
    inputs = {
        "1.1_face_shape": {"category": "round"},
        "1.2_forehead_ratio": {"band": "average"},
        "1.4_cheekbone": {"prominence": "moderate"},
    }
    result = glasses.compute(inputs)
    assert "angular/rectangular frames" in result["recommended_frame_shapes"]
    assert result["notes"] == []


def test_glasses_notes_for_prominent_cheekbones_and_tall_forehead():
    inputs = {
        "1.1_face_shape": {"category": "square"},
        "1.2_forehead_ratio": {"band": "tall"},
        "1.4_cheekbone": {"prominence": "high and prominent"},
    }
    result = glasses.compute(inputs)
    assert len(result["notes"]) == 2
