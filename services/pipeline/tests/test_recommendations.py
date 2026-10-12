"""Unit tests for Layer B recommendation modules (SPEC.md §4-6), calling
compute() directly with synthetic measurement dicts — no LandmarkSet or
CV dependency needed, matching the design goal in the architecture plan
(Layer B is unit-testable independent of the CV pipeline)."""

from __future__ import annotations

from services.pipeline.recommendations import beard, color_palette, feature_distinctiveness, gendered_styling, glasses, skincare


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
        "3.1_hair_density": {"density": "fine/thin-reading"},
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


def test_color_palette_not_assessed_without_skin_data():
    inputs = {
        "2.1_skin_tone": {"tone": "not assessed (no skin data)", "undertone": "not assessed (no skin data)"},
        "2.8_hair_color": {"color": "not assessed (no hair data)"},
        "2.9_eye_color": {"color": "not assessed (no eye data)"},
    }
    result = color_palette.compute(inputs)
    assert result["palette"] == "not assessed (insufficient skin/hair data)"
    assert result["example_colors"] == []


def test_color_palette_warm_light_is_spring():
    inputs = {
        "2.1_skin_tone": {"tone": "light", "undertone": "warm"},
        "2.8_hair_color": {"color": "blonde"},
        "2.9_eye_color": {"color": "green"},
    }
    result = color_palette.compute(inputs)
    assert result["palette"] == "Spring"
    assert "coral" in result["example_colors"]


def test_color_palette_cool_deep_is_winter():
    inputs = {
        "2.1_skin_tone": {"tone": "deep", "undertone": "cool"},
        "2.8_hair_color": {"color": "black"},
        "2.9_eye_color": {"color": "brown"},
    }
    result = color_palette.compute(inputs)
    assert result["palette"] == "Winter"


def test_feature_distinctiveness_awaits_preference_when_none_given():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "round"},
        "1.5_symmetry": {"band": "low"},
        "client_preference:attention_goal": None,
    }
    result = feature_distinctiveness.compute(inputs)
    assert result["status"] == "awaiting your preference"
    assert result["suggestions"] == []


def test_feature_distinctiveness_stand_out_direction():
    inputs = {
        "1.1_face_shape": {"category": "diamond"},
        "1.3_jaw_shape": {"category": "square"},
        "1.5_symmetry": {"band": "high"},
        "client_preference:attention_goal": "stand_out",
    }
    result = feature_distinctiveness.compute(inputs)
    assert result["status"] == "stand_out"
    assert len(result["suggestions"]) == 2
    assert "diamond face shape" in result["rationale"]


def test_gendered_styling_structured_band_and_suggestions():
    inputs = {
        "1.1_face_shape": {"category": "square"},
        "1.3_jaw_shape": {"category": "square"},
        "1.4_cheekbone": {"prominence": "high and prominent"},
        "client_preference:presentation_goal": "more_structured",
    }
    result = gendered_styling.compute(inputs)
    assert result["current_presentation"] == "leans moderately structured"
    assert len(result["suggestions"]) == 3


def test_gendered_styling_balanced_with_no_goal_has_no_suggestions():
    inputs = {
        "1.1_face_shape": {"category": "oval"},
        "1.3_jaw_shape": {"category": "tapered"},
        "1.4_cheekbone": {"prominence": "moderate"},
        "client_preference:presentation_goal": None,
    }
    result = gendered_styling.compute(inputs)
    assert result["current_presentation"] == "currently reads as balanced"
    assert result["suggestions"] == []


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
