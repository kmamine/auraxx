"""SPEC.md 6.1b — Expression & First-Impression Coaching (reframed from
"First Impression").

Registered as a Layer A measurement node (requires only
`LANDMARK_SET_INPUT`, same as every other module in this package) even
though SPEC files it under §6 — the registry's actual enforced rule is
"a MEASUREMENT may not depend on another MEASUREMENT," not a hard
section-number boundary, and this module's own structure (Definition/
Computation/Output, no composition of other measurements) matches
Phase 1/2's geometry modules, not a Layer B composite rule. SPEC's own
"Output" for this variable already *is* the coaching note itself — no
separate recommendation module wraps it, same as how ear_shape (1.6)
being a stub needs no recommendation either.

Computation: brow "furrow" proxy = average brow-to-eye vertical distance
normalized by face width (a tense/furrowed brow sits closer to the eye);
mouth "upturn" proxy = how far the average mouth-corner height sits
toward the nose vs. the chin along the nose-to-chin line (closer to the
nose reads as a lifted/smiling corner); mouth asymmetry = normalized
height difference between the two corners.

CALIBRATION NOTE: thresholds are a first pass, checked for a real
spread (not a single-bucket collapse) against real photos, but **not
verified against any labeled "reads as tense/neutral/smiling" ground
truth** — there's no such dataset available. Treat as a provisional,
best-effort coaching signal, not a validated expression classifier.
CLAUDE.md principle 2: framed as controllable, momentary expression
("in this shot"), never a structural/permanent trait.

Two real bugs caught by running against 37 real AFLW2000-3D photos:
(1) the mouth-corner-lift note had the comparison **backwards** —
`upturn_fraction` is *lower* when corners sit closer to the nose (i.e.
already lifted/smiling) and *higher* when closer to the chin (neutral),
but the original code fired the "try lifting your mouth corners" note
when the fraction was *low* — telling people whose mouths already read
as lifted to lift them more, and staying silent on genuinely neutral
ones. Flipped to fire on `upturn_fraction` *above* the threshold.
(2) The original threshold (0.45) sat above the real p90 (0.447),
collapsing 34/37 photos (92%) into one bucket regardless of direction.
Rebased near the real median (p50 0.340, full range 0.184-0.539) to
0.35, giving a genuine split instead.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry
from ._geometry import distance

_FURROW_RATIO_THRESHOLD = 0.17
_UPTURN_FRACTION_THRESHOLD = 0.35
_ASYMMETRY_RATIO_THRESHOLD = 0.03


@registry.register(
    id="6.1b_expression_coaching",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    p = landmark_set.points
    face_width = landmark_set.face_width_reference or 1.0

    brow_gap = (
        distance(p["brow_left"], p["eye_outer_left"]) + distance(p["brow_right"], p["eye_outer_right"])
    ) / 2
    furrow_ratio = brow_gap / face_width

    nose_y, chin_y = p["nose_tip"].y, p["chin"].y
    mouth_corner_y = (p["mouth_corner_left"].y + p["mouth_corner_right"].y) / 2
    face_vertical_span = (chin_y - nose_y) or 1.0
    upturn_fraction = (mouth_corner_y - nose_y) / face_vertical_span

    asymmetry_ratio = abs(p["mouth_corner_left"].y - p["mouth_corner_right"].y) / face_width

    notes: list[str] = []
    if furrow_ratio < _FURROW_RATIO_THRESHOLD:
        notes.append(
            "Your brow reads a little furrowed in this shot — a more relaxed brow often reads as more approachable in headshots."
        )
    if upturn_fraction > _UPTURN_FRACTION_THRESHOLD:
        notes.append("A slight mouth-corner lift in your next shot can read as a touch warmer/more open.")
    if asymmetry_ratio > _ASYMMETRY_RATIO_THRESHOLD:
        notes.append("Your smile reads a little asymmetric here — not an issue, just something a relaxed, natural smile can even out.")

    if not notes:
        finding = "Your expression reads relaxed and open in this shot."
    else:
        finding = " ".join(notes)

    raw_value = {
        "furrow_ratio": furrow_ratio,
        "upturn_fraction": upturn_fraction,
        "asymmetry_ratio": asymmetry_ratio,
        "notes": notes,
    }
    display_value = {"finding": finding}
    return raw_value, display_value
