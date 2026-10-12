"""Hair Color — supports SPEC.md 6.1's "hair color (sampled similarly to
skin tone via masked region)" input. SPEC never gives this its own
section number (it's listed only as one of 6.1's three inputs, alongside
skin tone 2.1 and eye color) — `2.8_hair_color` is this project's own
id, picked to read as "the same kind of §2-style patch-sampling
measurement as skin tone," the same reasoning `2.7_skincare_routine`
and `2.9_eye_color` follow.

Layer A measurement node. Classifies the hair patch's CIELAB reading
(`landmark_set.skin_samples["hair"]` — see extractor.py) into a
descriptive color category.

CALIBRATION NOTE: these band boundaries are a reasonable first pass
(darker/lighter L* bands, a red-dominance check for auburn, a
low-saturation check for gray/white) but are **not verified against any
hair-color ground truth** — no labeled dataset exists for this. Unlike
acne/hyperpigmentation's self-evident "100% in one bucket" failure, a
wrong color label here wouldn't necessarily look obviously broken
without real labels to check against. Treat as provisional.

Real bug caught by running against 37 real AFLW2000-3D photos: the
original red/auburn check (`a > 14 and a > b * 0.7`) fired on 13/37
photos (35%) — far above red hair's real-world population share.
Inspecting the raw a/b values showed most of those were warm
blonde/brown hair where *both* a and b run high together (general
warmth), not a-dominant-over-b (the actual hallmark of red/auburn);
`a > b * 0.7` is satisfied by almost any warm color, not specifically
red. Tightened to `a > 18 and a > b` (a must genuinely dominate b, not
just reach 70% of it).
"""

from __future__ import annotations

import math
from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry


@registry.register(
    id="2.8_hair_color",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    hair = landmark_set.skin_samples.get("hair")

    if hair is None:
        raw_value = {"has_hair_data": False, "mean_l": None, "mean_a": None, "mean_b": None, "color": None}
        display_value = {"color": "not assessed (no hair data)"}
        return raw_value, display_value

    l, a, b = hair.mean_l, hair.mean_a, hair.mean_b
    saturation = math.hypot(a, b)

    if l > 70 and saturation < 12:
        color = "gray/white"
    elif a > 18 and a > b:
        color = "red/auburn"
    elif l < 25:
        color = "black"
    elif l < 40:
        color = "dark brown"
    elif l < 55:
        color = "brown"
    elif l < 70:
        color = "light brown"
    else:
        color = "blonde"

    raw_value = {"has_hair_data": True, "mean_l": l, "mean_a": a, "mean_b": b, "color": color}
    display_value = {"color": color}
    return raw_value, display_value
