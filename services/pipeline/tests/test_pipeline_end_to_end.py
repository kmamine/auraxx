"""End-to-end proof that the full Phase 1 graph (all registered §1-3
measurement modules + §4-5 recommendation modules) runs through
services.pipeline.engine.registry against one synthetic LandmarkSet, with
traceability and the public/internal visibility split both holding.
"""

from __future__ import annotations

from services.pipeline import measurements, recommendations  # noqa: F401  registration
from services.pipeline.engine import Visibility, registry as default_registry

from .landmark_fixtures import make_landmark_set


def test_full_phase1_graph_runs_end_to_end():
    landmark_set = make_landmark_set()

    measurements_out, recommendations_out = default_registry.run(landmark_set)

    expected_measurement_ids = {
        "1.1_face_shape",
        "1.2_forehead_ratio",
        "1.3_jaw_shape",
        "1.4_cheekbone",
        "1.5_symmetry",
        "3.1_hair_density",
    }
    assert expected_measurement_ids <= measurements_out.keys()
    assert {"4.1_beard_shape", "5.1_glasses_frames"} <= recommendations_out.keys()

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
