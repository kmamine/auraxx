"""End-to-end proof that the *entire* registered graph (all of SPEC §1-6
that this pipeline implements, including the intentionally-stubbed
1.6_ear_shape and 6.3_age_bracket) runs through
services.pipeline.engine.registry against one synthetic LandmarkSet, with
traceability, the public/internal visibility split, client-preference
resolution, and the registry's per-node fault tolerance (a stub's
NotImplementedError doesn't take down the rest of the report) all
holding.
"""

from __future__ import annotations

from services.pipeline import measurements, recommendations  # noqa: F401  registration
from services.pipeline.engine import Visibility, registry as default_registry

from .landmark_fixtures import make_landmark_set


def test_full_graph_runs_end_to_end():
    landmark_set = make_landmark_set()

    measurements_out, recommendations_out = default_registry.run(
        landmark_set,
        client_preferences={"attention_goal": "blend_in", "presentation_goal": "more_soft"},
    )

    expected_measurement_ids = {
        "1.1_face_shape",
        "1.2_forehead_ratio",
        "1.3_jaw_shape",
        "1.4_cheekbone",
        "1.5_symmetry",
        "1.7_chin",
        "1.8_nose_profile",
        "2.1_skin_tone",
        "2.2_acne",
        "2.3_hyperpigmentation",
        "2.4_redness",
        "2.5_skin_texture",
        "2.6_under_eye",
        "2.8_hair_color",
        "2.9_eye_color",
        "3.1_hair_density",
        "6.1b_expression_coaching",
    }
    assert expected_measurement_ids <= measurements_out.keys()
    expected_recommendation_ids = {
        "4.1_beard_shape",
        "5.1_glasses_frames",
        "2.7_skincare_routine",
        "6.1_color_palette",
        "6.1a_feature_distinctiveness",
        "6.2_gendered_styling",
    }
    assert expected_recommendation_ids <= recommendations_out.keys()

    # 1.6_ear_shape and 6.3_age_bracket are deliberate stubs
    # (NotImplementedError, see ear_shape.py/age_bracket.py) — absent
    # from the output, not crashing run().
    assert "1.6_ear_shape" not in measurements_out
    assert "6.3_age_bracket" not in measurements_out

    # Client preferences actually reached the nodes that declared them.
    assert recommendations_out["6.1a_feature_distinctiveness"].output["status"] == "blend_in"
    assert recommendations_out["6.2_gendered_styling"].output["suggestions"] != []

    # No profile photo in this fixture -> nose_profile/chin's profile-only
    # fields report "not assessed" rather than raising or guessing.
    assert measurements_out["1.8_nose_profile"].display_value["category"] == (
        "not assessed (no profile photo provided)"
    )
    assert measurements_out["1.7_chin"].display_value["projection"] == (
        "not assessed (no profile photo provided)"
    )

    # Internal-only enforcement: symmetry never carries a public display_value.
    symmetry_result = measurements_out["1.5_symmetry"]
    assert symmetry_result.visibility is Visibility.INTERNAL_ONLY
    assert symmetry_result.display_value is None

    # Traceability: a recommendation's input_measurement_ids includes an
    # internal-only measurement it consumed, even though that measurement
    # itself is never displayed — traceability and display are separate.
    beard_result = recommendations_out["4.1_beard_shape"]
    assert "1.5_symmetry" in beard_result.input_measurement_ids
    assert "1.3_jaw_shape" in beard_result.input_measurement_ids
    # SPEC.md 1.7's own wording: chin projection "refines beard fullness
    # recommendation" -- it must not be a measurement with no consumer.
    assert "1.7_chin" in beard_result.input_measurement_ids

    glasses_result = recommendations_out["5.1_glasses_frames"]
    assert "1.1_face_shape" in glasses_result.input_measurement_ids

    # Report-assembly style filter (architecture plan §7 belt-and-suspenders
    # pass): only visibility=public measurements would ever reach a client.
    public_measurements = {
        variable_id: m for variable_id, m in measurements_out.items() if m.visibility is Visibility.PUBLIC
    }
    assert "1.5_symmetry" not in public_measurements
    assert "1.1_face_shape" in public_measurements
    for m in public_measurements.values():
        assert m.display_value is not None
