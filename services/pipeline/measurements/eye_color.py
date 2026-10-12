"""Eye Color — supports SPEC.md 6.1's "eye color (sampled from iris
region)" input. Same unnumbered-input situation as hair_color.py;
`2.9_eye_color` is this project's own id.

Layer A measurement node. Averages the iris_left/iris_right CIELAB
readings (`landmark_set.skin_samples` — see extractor.py's deliberately
small iris patch size, chosen to stay within the iris and avoid the
pupil/sclera/eyelid) and classifies into a descriptive color category.

CALIBRATION NOTE: same provisional status as hair_color.py — no eye-
color ground truth dataset exists to verify these bands against. The
iris patch is also the most failure-prone of all the patches this
pipeline samples (smallest target, most exposed to pupil-dilation
variance and eyelash/eyelid intrusion) — treat low confidence as the
default here more than any other §2/§6.1 measurement.

Real bug caught by running against 37 real AFLW2000-3D photos: "gray"
fired on 14/37 (38%), far above real eye-color demographics (brown
should dominate worldwide). The low-saturation rows behind that were
mostly also very low-L* (near-black) — almost certainly the small iris
patch catching pupil-edge pixels, which read dark and desaturated
regardless of true iris color, not genuinely gray/light eyes (which
read desaturated *and* lighter). Fixed: a dark+desaturated reading
(L < 20) now falls through to "brown" instead of "gray" — "gray"
requires low saturation *and* at least moderate lightness.
"""

from __future__ import annotations

import math
from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_REQUIRED_PATCHES = ("iris_left", "iris_right")


@registry.register(
    id="2.9_eye_color",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _REQUIRED_PATCHES)
    if not has_data:
        raw_value = {"has_eye_data": False, "mean_l": None, "mean_a": None, "mean_b": None, "color": None}
        display_value = {"color": "not assessed (no eye data)"}
        return raw_value, display_value

    l = (samples["iris_left"].mean_l + samples["iris_right"].mean_l) / 2
    a = (samples["iris_left"].mean_a + samples["iris_right"].mean_a) / 2
    b = (samples["iris_left"].mean_b + samples["iris_right"].mean_b) / 2
    saturation = math.hypot(a, b)

    if b < -2:
        color = "blue"
    elif saturation < 6 and l >= 20:
        color = "gray"
    elif b > 2 and a < 3:
        color = "green"
    elif a >= 3 and b < 10:
        color = "hazel"
    else:
        color = "brown"

    raw_value = {"has_eye_data": True, "mean_l": l, "mean_a": a, "mean_b": b, "color": color}
    display_value = {"color": color}
    return raw_value, display_value
