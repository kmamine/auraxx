"""SPEC.md 1.2 — Forehead Height Ratio.

Layer A measurement node. Brow-to-hairline distance divided by total face
length. Feeds bangs-suitability guidance and glasses-frame recommendation
(5.1).

CALIBRATION NOTE: MediaPipe Face Mesh has no hairline landmarks — this
uses `forehead_top` (see mediapipe_points.py) as a hairline proxy, which
consistently *underestimates* true forehead height, so SPEC's own bands
(<0.30 short / 0.30-0.38 average / >0.38 tall, written for a true
hairline measurement) don't apply here. Bands below were instead derived
from real output: 30 real synthetic test photos
(data/test-photos/, see NOTICE.md) produced ratios ranging 0.149-0.207
(median 0.179) with this exact proxy — SPEC's bands would have called
100% of them "short". Bands below split that observed range into
rough thirds. This is a legitimate empirical calibration for *this*
proxy metric, but n=30 from one synthetic dataset is still a thin
sample — revisit against a larger, more demographically varied set
before trusting it in production, per SPEC's own calibration caveat.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import distance, midpoint


@registry.register(
    id="1.2_forehead_ratio",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    brow_mid = midpoint(p["brow_left"], p["brow_right"])
    forehead_height = distance(p["forehead_top"], brow_mid)
    total_face_length = distance(p["forehead_top"], p["chin"])
    ratio = forehead_height / total_face_length if total_face_length else 0.0

    if ratio < 0.165:
        band = "short"
    elif ratio <= 0.190:
        band = "average"
    else:
        band = "tall"

    raw_value = {"ratio": ratio, "band": band}
    display_value = {"band": band}
    return raw_value, display_value
