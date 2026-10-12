"""SPEC.md 1.1 — Face Shape Classification.

Layer A measurement node. Classifies the overall face outline
(oval/round/square/heart/diamond/oblong/triangle) from forehead, cheekbone,
and jaw width ratios plus face length, all derived from the landmark set.
Feeds beard-shape (4.1) and glasses-frame (5.1) recommendations.

CALIBRATION NOTE: thresholds below mirror common consumer
face-shape-quiz heuristics.

First pass against 30 real synthetic photos (data/test-photos/, see
NOTICE.md) found 25/30 classified "heart", 5/30 "oval", zero anything
else. Root-caused via visual landmark-overlay verification (see
mediapipe_points.py's CALIBRATION STATUS) to a real bug, not sample
skew: `TEMPLE_LEFT/RIGHT` sat almost on top of `CHEEKBONE_LEFT/RIGHT`
(both near the ear), so forehead_width ≈ cheek_width always, which
pinned every face into the "heart" branch below. Fixed by correcting
those indices (127/356 → 21/251).

Re-tested after the fix: 27/30 "oval", 2/30 "diamond", 1/30 "heart",
still zero square/round/triangle/oblong. This distribution is far more
anthropometrically plausible (SFHQ Part 3 is curated/idealized synthetic
faces, and "oval" being the dominant classification for a
conventionally-balanced, curated face set is a believable outcome, not
an obvious bug pattern like the pre-fix "always heart" was). The
remaining zero square/round/triangle/oblong still traces to jaw_width
running ~75-85% of forehead/cheek width in this sample — but
`jaw_corner_left/right` were separately visually verified as correctly
placed on the true jaw contour (see mediapipe_points.py), so this
residual skew most likely reflects real dataset composition (a curated
synthetic set under-representing square/round jaws) rather than a
landmark bug. Not threshold-patched — would need a demographically
broader / real-camera-photo test set to confirm before adjusting, per
SPEC.md's own "tunable per demographic calibration data" caveat.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import angle_degrees, distance


@registry.register(
    id="1.1_face_shape",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    forehead_width = distance(p["temple_left"], p["temple_right"])
    cheek_width = distance(p["cheekbone_left"], p["cheekbone_right"])
    jaw_width = distance(p["jaw_corner_left"], p["jaw_corner_right"])
    face_length = distance(p["forehead_top"], p["chin"])
    jaw_angle = angle_degrees(p["jaw_corner_left"], p["chin"], p["jaw_corner_right"])

    widths = (forehead_width, cheek_width, jaw_width)
    widths_similar = (max(widths) / min(widths)) < 1.10 if min(widths) else False
    length_to_width_ratio = face_length / cheek_width if cheek_width else 0.0

    if widths_similar and length_to_width_ratio < 1.25:
        category = "square" if jaw_angle < 128 else "round"
    elif length_to_width_ratio > 1.5:
        category = "oblong"
    elif cheek_width > jaw_width * 1.10 and cheek_width > forehead_width * 1.10:
        category = "diamond"
    elif forehead_width > jaw_width * 1.15 and forehead_width >= cheek_width:
        category = "heart"
    elif jaw_width > cheek_width and jaw_width > forehead_width:
        category = "triangle"
    else:
        category = "oval"

    raw_value = {
        "forehead_width": forehead_width,
        "cheek_width": cheek_width,
        "jaw_width": jaw_width,
        "face_length": face_length,
        "jaw_angle_degrees": jaw_angle,
        "category": category,
    }
    display_value = {"category": category}
    return raw_value, display_value
