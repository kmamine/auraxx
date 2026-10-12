"""SPEC.md 2.4 — Redness.

Layer A measurement node. Compares average cheek a* (CIELAB red-green
channel) against the forehead patch as a same-face baseline — cheeks
read redder than forehead on skin with visible redness/irritation in
most casual photos, a reasonable neutral reference without needing a
population baseline. CLAUDE.md principle 7: descriptive language only,
never a diagnosis ("visible redness in the cheek area", not "you have
rosacea"), with a standing dermatologist-referral note for anything
moderate/notable — enforced here in `display_value`, not left to the
frontend to remember to add.

CALIBRATION NOTE: provisional — see CLAUDE.md for the real-photo
calibration run and its caveats (thin/curated sample, no lighting
normalization). Severity bands are an initial, round-number split of the
observed elevation range, same methodology as forehead_ratio.py's
original pass before recalibration — revisit if real submissions skew
into one band the way forehead_ratio/cheekbone did at first.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_DERMATOLOGIST_NOTE = (
    "If this looks persistent or severe to you, a dermatologist can give a proper read on it — "
    "this is a general visual observation, not a diagnosis."
)


@registry.register(
    id="2.4_redness",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    required = ("forehead", "cheek_left", "cheek_right")
    has_data = all(name in samples for name in required)
    if not has_data:
        raw_value = {"has_skin_data": False, "elevation": None, "severity": None}
        display_value = {"severity": None, "finding": "not assessed (no skin data)"}
        return raw_value, display_value

    cheek_a = (samples["cheek_left"].mean_a + samples["cheek_right"].mean_a) / 2
    elevation = cheek_a - samples["forehead"].mean_a

    if elevation < 3:
        severity = "minimal"
    elif elevation < 7:
        severity = "mild"
    elif elevation < 12:
        severity = "moderate"
    else:
        severity = "notable"

    raw_value = {"has_skin_data": True, "elevation": elevation, "severity": severity}

    if severity == "minimal":
        display_value: dict[str, Any] = {"severity": "minimal", "finding": "no notable redness detected"}
    else:
        display_value = {"severity": severity, "finding": f"{severity} visible redness in the cheek area"}
        if severity in ("moderate", "notable"):
            display_value["note"] = _DERMATOLOGIST_NOTE
    return raw_value, display_value
