"""Unit tests for Layer B recommendation modules (SPEC.md §4-6), calling
compute() directly with synthetic measurement dicts — no LandmarkSet or
CV dependency needed, matching the design goal in the architecture plan
(Layer B is unit-testable independent of the CV pipeline)."""

from __future__ import annotations

from services.pipeline.recommendations import beard, glasses, skincare


def test_beard_round_jaw_no_notes_for_neutral_inputs():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "1.7_chin": {"width": "average", "projection": "average projection"},
        "3.1_hair_density": {"density": "medium"},
    }
    result = beard.compute(inputs)
    assert "squared-off" in result["beard_shape"]
    assert result["notes"] == []


def test_beard_no_note_when_chin_not_assessed():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "1.7_chin": {"width": "average", "projection": "not assessed (no profile photo provided)"},
        "3.1_hair_density": {"density": "medium"},
    }
    result = beard.compute(inputs)
    assert result["notes"] == []


def test_beard_notes_appear_for_thin_hair_and_asymmetry():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "tapered"},
        "1.5_symmetry": {"band": "high"},
        "1.7_chin": {"width": "average", "projection": "average projection"},
        "3.1_hair_density": {"density": "thin"},
    }
    result = beard.compute(inputs)
    assert len(result["notes"]) == 2


def test_beard_note_for_weaker_chin_projection():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "1.7_chin": {"width": "narrow", "projection": "weaker projection"},
        "3.1_hair_density": {"density": "medium"},
    }
    result = beard.compute(inputs)
    assert len(result["notes"]) == 1
    assert "fuller coverage" in result["notes"][0]


def test_beard_note_for_strong_chin_projection():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "1.7_chin": {"width": "wide", "projection": "strong projection"},
        "3.1_hair_density": {"density": "medium"},
    }
    result = beard.compute(inputs)
    assert len(result["notes"]) == 1
    assert "already reads with definition" in result["notes"][0]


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


def test_skincare_no_suggestions_for_clear_inputs():
    inputs = {
        "2.2_acne": {"severity": "none", "finding": "no notable breakout activity detected"},
        "2.3_hyperpigmentation": {"severity": "none", "finding": "no notable dark spots detected"},
        "2.4_redness": {"severity": "minimal", "finding": "no notable redness detected"},
        "2.5_skin_texture": {"texture": "smooth"},
        "2.6_under_eye": {"category": "minimal", "finding": "no notable under-eye darkness"},
    }
    result = skincare.compute(inputs)
    assert result["suggestions"] == []
    assert result["notes"] == []
    assert result["routine"]  # base routine always present


def test_skincare_suggestions_and_deduped_notes_for_findings():
    shared_note = "see a dermatologist note"
    inputs = {
        "2.2_acne": {"severity": "notable", "finding": "notable...", "note": shared_note},
        "2.3_hyperpigmentation": {"severity": "moderate", "finding": "moderate...", "note": shared_note},
        "2.4_redness": {"severity": "mild", "finding": "mild visible redness in the cheek area"},
        "2.5_skin_texture": {"texture": "more visible texture/pores"},
        "2.6_under_eye": {"category": "noticeable dark circles", "finding": "noticeable dark circles", "note": "lifestyle note"},
    }
    result = skincare.compute(inputs)
    assert len(result["suggestions"]) == 5  # acne, hyperpigmentation, redness, texture, under-eye each fire
    # Same dermatologist note appeared on both acne and hyperpigmentation -- deduped to one.
    assert result["notes"].count(shared_note) == 1
    assert "lifestyle note" in result["notes"]
