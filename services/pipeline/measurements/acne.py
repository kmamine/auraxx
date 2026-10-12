"""SPEC.md 2.2 — Acne / Blemishes.

Layer A measurement node. SPEC offers two computation routes: "blob
detection on redness/inflammation channels" or "a trained segmentation
model" — no trained model exists in this pipeline (same honest
not-yet-trained status as hair_density, 3.1), so this implements the
classical-CV route, approximated at the patch level: for each of
forehead/cheek_left/cheek_right/chin, a local "irritation score" =
(that patch's a* minus the minimum a* across the four patches) +
(that patch's texture_variance minus the minimum texture_variance across
the four patches) — a spot that's both redder *and* rougher than the
calmest/smoothest patch on the same face reads as more consistent with a
breakout than either signal alone. This is patch-level (a handful of
fixed sample points), not pixel-level blob/lesion detection — it can
suggest a region looks irritated, not count or outline individual
blemishes. Flagged clearly, not glossed over.

CLAUDE.md principle 7: descriptive, non-diagnostic language ("visible
texture/redness in the ... area", never "you have acne"), standing
dermatologist note for moderate/notable findings.

CALIBRATION NOTE: ran the real extractor across 37 real AFLW2000-3D
photos (data/test-photos/aflw2000-3d-sample/, see NOTICE.md); max_score
ranged 8.2-3756.1 (p25 47.7, p50 128.0, p75 319.1) — the original guessed
bands (<8/<16/<28) put 30/37 photos in "notable", the same single-bucket
failure forehead_ratio.py/cheekbone.py/chin.py already hit. Bands below
are rebased on the real quartile spread instead (none/mild/moderate/
notable roughly 25% each). texture_variance (and therefore this score)
can spike hard on a single patch for reasons unrelated to skin condition
— stray hair strands, jewelry, or a shadow edge crossing a sample point —
so the long right tail (max 3756 vs. p75 of 319) is as likely to reflect
sampling noise on a handful of photos as it is real skin texture;
revisit with a larger, cleaner sample before trusting the "notable" band
specifically.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_CHECK_PATCHES = ("forehead", "cheek_left", "cheek_right", "chin")

_DERMATOLOGIST_NOTE = (
    "If breakouts are persistent, painful, or not improving with an over-the-counter routine, a "
    "dermatologist can give a proper read on it — this is a general visual observation, not a diagnosis."
)


@registry.register(
    id="2.2_acne",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _CHECK_PATCHES)
    if not has_data:
        raw_value = {"has_skin_data": False, "max_score": None, "region": None, "severity": None}
        display_value = {"severity": None, "finding": "not assessed (no skin data)"}
        return raw_value, display_value

    a_values = {name: samples[name].mean_a for name in _CHECK_PATCHES}
    texture_values = {name: samples[name].texture_variance for name in _CHECK_PATCHES}
    min_a, min_texture = min(a_values.values()), min(texture_values.values())

    scores = {
        name: (a_values[name] - min_a) + (texture_values[name] - min_texture) for name in _CHECK_PATCHES
    }
    region, max_score = max(scores.items(), key=lambda kv: kv[1])

    if max_score < 50:
        severity = "none"
    elif max_score < 130:
        severity = "mild"
    elif max_score < 320:
        severity = "moderate"
    else:
        severity = "notable"

    raw_value = {
        "has_skin_data": True,
        "max_score": max_score,
        "region": region,
        "severity": severity,
    }

    if severity == "none":
        display_value: dict[str, Any] = {"severity": "none", "finding": "no notable breakout activity detected"}
    else:
        display_value = {
            "severity": severity,
            "finding": f"{severity} visible texture/redness in the {region.replace('_', ' ')} area, "
            "consistent with visible blemishes",
        }
        if severity in ("moderate", "notable"):
            display_value["note"] = _DERMATOLOGIST_NOTE
    return raw_value, display_value
