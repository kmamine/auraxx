"""SPEC.md 1.4 — Cheekbone Prominence & Position.

Layer A measurement node. True zygomatic-to-facial-plane depth needs
shading/3D cues SPEC.md itself only offers as a proxy for single 2D
photos; this implementation uses the two aspects that are directly
measurable from 2D landmarks instead: how much wider the cheekbones are
than the forehead/jaw (prominence proxy), and where they sit vertically
between the eye line and chin (position). Feeds contouring/highlighting
placement and glasses-frame recommendation (5.1).

CALIBRATION NOTE: `prominence_ratio` (cheek width vs. the average of
forehead/jaw width) is structurally almost always > 1.0 — cheekbones are
anatomically the widest point on most faces — so a naive "prominent if >
1.0" threshold would call nearly everyone prominent. Bands below were
derived from real output: 30 real synthetic test photos
(data/test-photos/, see NOTICE.md) produced ratios in a tight 1.075-1.123
range (median 1.103) with the original 0.95/1.05 bands (copied from
SPEC.md's language without deriving them from this specific ratio
definition) — every single photo landed in "high and prominent". Bands
below split the observed range into rough thirds instead — a legitimate
empirical calibration for *this* ratio definition, but n=30 from one
synthetic dataset is still thin — revisit against a larger, more
demographically varied set before trusting it in production.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import distance


@registry.register(
    id="1.4_cheekbone",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    cheek_width = distance(p["cheekbone_left"], p["cheekbone_right"])
    jaw_width = distance(p["jaw_corner_left"], p["jaw_corner_right"])
    forehead_width = distance(p["temple_left"], p["temple_right"])
    avg_reference_width = (jaw_width + forehead_width) / 2
    prominence_ratio = cheek_width / avg_reference_width if avg_reference_width else 0.0

    if prominence_ratio > 1.11:
        prominence = "high and prominent"
    elif prominence_ratio >= 1.09:
        prominence = "moderate"
    else:
        prominence = "subtle"

    # Image y grows downward; 0 ≈ eye line, 1 ≈ chin.
    eye_line_y = (p["eye_outer_left"].y + p["eye_outer_right"].y) / 2
    cheek_y = (p["cheekbone_left"].y + p["cheekbone_right"].y) / 2
    chin_y = p["chin"].y
    span = chin_y - eye_line_y
    vertical_ratio = (cheek_y - eye_line_y) / span if span else 0.0

    if vertical_ratio < 0.35:
        vertical_position = "high (near the eyes)"
    elif vertical_ratio <= 0.55:
        vertical_position = "mid-face"
    else:
        vertical_position = "low (near the jaw)"

    raw_value = {
        "prominence_ratio": prominence_ratio,
        "vertical_ratio": vertical_ratio,
        "prominence": prominence,
        "vertical_position": vertical_position,
    }
    display_value = {"prominence": prominence, "vertical_position": vertical_position}
    return raw_value, display_value
