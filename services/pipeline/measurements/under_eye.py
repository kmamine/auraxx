"""SPEC.md 2.6 — Under-Eye Condition (dark circles, puffiness).

Layer A measurement node. Covers darkness only — compares the average
under_eye_left/right L* against the average cheek_left/right L* as a
same-face baseline (the infraorbital area reading notably darker than
the cheek is the classic "dark circles" signal). **Puffiness is not
implemented.** SPEC's own computation note calls for "contour/shadow
analysis for puffiness (bulge detection via landmark curvature under the
eye)" — this pipeline doesn't have a dense enough under-eye landmark
contour wired up to do real curvature/bulge detection, and a fabricated
proxy would be exactly the kind of weak-signal shortcut this project
avoids (see CLAUDE.md). Honest gap, same category as 1.6 ear shape —
`raw_value["puffiness_assessed"]` is always `False` so this is visible
in the data, not just this docstring.

CLAUDE.md principle 7: descriptive, non-medical language; the
sleep/hydration note is a general wellness note, not a diagnosis or
treatment claim.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_REQUIRED_PATCHES = ("under_eye_left", "under_eye_right", "cheek_left", "cheek_right")

_LIFESTYLE_NOTE = "General sleep and hydration habits can also affect how this area looks day to day."


@registry.register(
    id="2.6_under_eye",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _REQUIRED_PATCHES)
    if not has_data:
        raw_value = {"has_skin_data": False, "darkness_deviation": None, "category": None, "puffiness_assessed": False}
        display_value = {"category": None, "finding": "not assessed (no skin data)"}
        return raw_value, display_value

    under_eye_l = (samples["under_eye_left"].mean_l + samples["under_eye_right"].mean_l) / 2
    cheek_l = (samples["cheek_left"].mean_l + samples["cheek_right"].mean_l) / 2
    deviation = cheek_l - under_eye_l  # positive -> under-eye is darker than cheek

    if deviation < 3:
        category = "minimal"
    elif deviation < 7:
        category = "mild shadowing"
    else:
        category = "noticeable dark circles"

    raw_value = {
        "has_skin_data": True,
        "darkness_deviation": deviation,
        "category": category,
        "puffiness_assessed": False,
    }

    if category == "minimal":
        display_value: dict[str, Any] = {"category": "minimal", "finding": "no notable under-eye darkness"}
    else:
        display_value = {"category": category, "finding": category, "note": _LIFESTYLE_NOTE}
    return raw_value, display_value
