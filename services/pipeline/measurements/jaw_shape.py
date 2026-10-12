"""SPEC.md 1.3 — Jaw Shape Classification.

Layer A measurement node. Angle at the chin between the two jaw corners
(gonion-menton-gonion), plus jaw-to-cheekbone width ratio, bucketed into
round/square/tapered/pointed. Feeds beard-shape recommendation (4.1).

CALIBRATION NOTE: see face_shape.py — same unverified-threshold caveat.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import angle_degrees, distance


@registry.register(
    id="1.3_jaw_shape",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    jaw_angle = angle_degrees(p["jaw_corner_left"], p["chin"], p["jaw_corner_right"])
    jaw_width = distance(p["jaw_corner_left"], p["jaw_corner_right"])
    cheek_width = distance(p["cheekbone_left"], p["cheekbone_right"])
    jaw_to_cheek_ratio = jaw_width / cheek_width if cheek_width else 0.0

    if jaw_angle < 110:
        category = "pointed"
    elif jaw_angle < 130 and jaw_to_cheek_ratio >= 0.9:
        category = "square"
    elif jaw_angle >= 130:
        category = "round"
    else:
        category = "tapered"

    raw_value = {
        "jaw_angle_degrees": jaw_angle,
        "jaw_to_cheek_ratio": jaw_to_cheek_ratio,
        "category": category,
    }
    display_value = {"category": category}
    return raw_value, display_value
