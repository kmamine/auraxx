"""SPEC.md 1.7 — Chin Projection & Width.

Layer A measurement node. Width is always computed from the frontal
photo (CHIN_LEFT/RIGHT, see mediapipe_points.py — picked to sit at the
menton's own height, narrower than JAW_CORNER). Projection needs the
profile photo (`services/pipeline/landmarks/extractor.py` only extracts
`profile_*` midline points when one was submitted) — when it's missing,
projection is reported as not assessed rather than guessed from frontal
shading cues (SPEC allows that as a fallback; not implemented here,
narrower proxy than guessing from a profile that may not have been given).

CALIBRATION NOTE: width bands below are derived the same way as the rest
of Phase 1 — real output, not SPEC's prose taken literally. Ran the real
extractor + pose guard (services/pipeline/validation/photo_quality.py's
MIN_FRONTALITY_RATIO) across all 150 real AFLW2000-3D photos
(data/test-photos/aflw2000-3d-sample/, see NOTICE.md); 101 passed the
pose guard (33 rejected as too turned, 16 no-face). width_ratio on those
101 ranged 0.212-0.410 (median 0.322, p25 0.308, p75 0.337) — an initial
guess of <0.40/0.40-0.50/>0.50 (SPEC's own numbers) would have put 100/101
in "narrow", the same single-bucket failure forehead_ratio.py and
cheekbone.py already hit. Bands below instead split on the p25/p75-ish
boundaries of the observed distribution (<0.31 / 0.31-0.34 / >0.34), which
gives a real 28/51/22 split across the sample. n=101 from one dataset is
still a single population — revisit with a larger, more demographically
varied set before trusting it in production, per SPEC's own calibration
caveat.

Projection bands are **provisional and unverified** — our "profile" test
photos would be strong 3/4 turns (MediaPipe fails outright on true ~90°
profile, see extractor.py), not true profiles, and projection's geometry
is sensitive to exactly how turned the photo is. No real profile photos
have been run through this yet (AFLW2000-3D is single-image-per-identity,
not matched frontal/profile pairs). Treat the projection category as a
rough direction, not a calibrated measurement, until tested against real
profile submissions.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import distance

_PROFILE_POINTS = ("profile_forehead_top", "profile_nose_bridge", "profile_nose_tip", "profile_chin")


@registry.register(
    id="1.7_chin",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    chin_width = distance(p["chin_left"], p["chin_right"])
    cheek_width = distance(p["cheekbone_left"], p["cheekbone_right"])
    width_ratio = chin_width / cheek_width if cheek_width else 0.0

    if width_ratio < 0.31:
        width_category = "narrow"
    elif width_ratio <= 0.34:
        width_category = "average"
    else:
        width_category = "wide"

    has_profile_data = all(name in p for name in _PROFILE_POINTS)
    projection_ratio: float | None = None
    projection_category: str | None = None

    if has_profile_data:
        bridge = p["profile_nose_bridge"]
        tip = p["profile_nose_tip"]
        chin_pt = p["profile_chin"]
        nose_depth = distance(bridge, tip)
        forward_sign = 1.0 if (tip.x - bridge.x) >= 0 else -1.0
        projection_ratio = ((chin_pt.x - bridge.x) * forward_sign) / nose_depth if nose_depth else 0.0

        if projection_ratio < 0.3:
            projection_category = "weaker projection"
        elif projection_ratio <= 0.7:
            projection_category = "average projection"
        else:
            projection_category = "strong projection"

    raw_value = {
        "chin_width": chin_width,
        "width_ratio": width_ratio,
        "width_category": width_category,
        "has_profile_data": has_profile_data,
        "projection_ratio": projection_ratio,
        "projection_category": projection_category,
    }
    display_value = {
        "width": width_category,
        "projection": projection_category or "not assessed (no profile photo provided)",
    }
    return raw_value, display_value
