"""SPEC.md 1.5 — Facial Symmetry (internal use only).

Layer A measurement node. For each bilateral landmark pair, compares how
far each side sits from the facial midline (nose bridge x-coordinate);
the average absolute left/right difference, normalized by face width, is
the asymmetry signal. `visibility` is INTERNAL_ONLY by declaration — the
raw percentage must never reach a public API response (see the
architecture plan, section 7, and apps/api/app/schemas.py). Feeds
beard-shape recommendation (4.1) and photo-angle guidance.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import distance

_BILATERAL_PAIRS = (
    ("temple_left", "temple_right"),
    ("cheekbone_left", "cheekbone_right"),
    ("jaw_corner_left", "jaw_corner_right"),
    ("eye_outer_left", "eye_outer_right"),
    ("eye_inner_left", "eye_inner_right"),
    ("mouth_corner_left", "mouth_corner_right"),
    ("brow_left", "brow_right"),
)


@registry.register(
    id="1.5_symmetry",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.INTERNAL_ONLY,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points
    midline_x = p["nose_bridge"].x

    deviations = []
    for left_name, right_name in _BILATERAL_PAIRS:
        left_dist = abs(p[left_name].x - midline_x)
        right_dist = abs(p[right_name].x - midline_x)
        deviations.append(abs(left_dist - right_dist))

    avg_deviation = sum(deviations) / len(deviations)
    normalized = (
        avg_deviation / landmark_set.face_width_reference
        if landmark_set.face_width_reference
        else 0.0
    )

    if normalized < 0.02:
        band = "low"
    elif normalized < 0.05:
        band = "moderate"
    else:
        band = "high"

    # raw_value carries the band too — Layer B nodes (e.g. beard, 4.1) may
    # read it freely; only visibility=PUBLIC display_value would ever be
    # eligible for the client response, and this node has none.
    raw_value = {"normalized_displacement": normalized, "band": band}
    display_value = None
    return raw_value, display_value
