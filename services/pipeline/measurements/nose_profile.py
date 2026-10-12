"""SPEC.md 1.8 — Nose Profile Classification.

Layer A measurement node. SPEC's own definition requires a profile or
3/4 photo — the bridge/tip angle isn't present in a straight-on frontal
shot at all, not just less accurate. When no profile photo was submitted
(`services/pipeline/landmarks/extractor.py` only adds `profile_*` points
when one was given), this reports `"not assessed"` rather than guessing.

Computes the angle at the nose bridge between the forehead and the nose
tip (`angle_degrees(profile_forehead_top, profile_nose_bridge,
profile_nose_tip)`) as a proxy for the nasofrontal angle — this is *not*
the exact clinical nasofrontal-angle definition (that's measured from the
glabella along the nasal dorsum), just a reasonable analog from the
landmarks this pipeline actually has.

CALIBRATION NOTE: provisional and unverified, same caveat as
chin.py's projection — MediaPipe fails outright on a true ~90° profile
(confirmed by direct testing), so in practice "profile photo" here means
a strong 3/4 turn. The band boundary below is a starting guess, not
derived from real profile submissions; revisit once real ones exist.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import angle_degrees

_PROFILE_POINTS = ("profile_forehead_top", "profile_nose_bridge", "profile_nose_tip")


@registry.register(
    id="1.8_nose_profile",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points

    has_profile_data = all(name in p for name in _PROFILE_POINTS)
    if not has_profile_data:
        raw_value = {"has_profile_data": False, "angle_degrees": None, "category": None}
        display_value = {"category": "not assessed (no profile photo provided)"}
        return raw_value, display_value

    angle = angle_degrees(p["profile_forehead_top"], p["profile_nose_bridge"], p["profile_nose_tip"])
    category = "straighter bridge" if angle >= 160 else "curved bridge"

    raw_value = {"has_profile_data": True, "angle_degrees": angle, "category": category}
    display_value = {"category": category}
    return raw_value, display_value
