"""SPEC.md 2.3 — Hyperpigmentation / Dark Spots.

Layer A measurement node. SPEC's own computation is "local deviation in
L* value vs. the median skin tone sampled elsewhere on the face; cluster
contiguous deviant regions" — this pipeline only has a handful of fixed
landmark-anchored patches (forehead, cheek_left/right, chin; under_eye
excluded since its own darkness has a separate meaning, see under_eye.py)
rather than a dense grid or segmentation mask, so "clustering contiguous
regions" isn't literally possible here. What this computes instead: each
patch's L* deviation from the per-face median across those same patches,
and reports the single most-deviant (darkest) patch as a coarse
location — a real approximation of SPEC's intent, not the full technique.
CLAUDE.md principle 7: descriptive, non-diagnostic language, with a
standing dermatologist note for anything moderate/notable.

CALIBRATION NOTE: ran the real extractor across 37 real AFLW2000-3D
photos (data/test-photos/aflw2000-3d-sample/, see NOTICE.md);
max_deviation ranged 1.9-64.6 (p25 7.0, p50 16.8, p75 27.2) — the
original guessed bands (<2/<4/<7) put 28/37 photos in "notable", the
same single-bucket failure forehead_ratio.py/cheekbone.py/chin.py/
acne.py already hit. Bands below are rebased on the real quartile
spread instead.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_CHECK_PATCHES = ("forehead", "cheek_left", "cheek_right", "chin")

_DERMATOLOGIST_NOTE = (
    "If any dark spots look new, are changing, or concern you, a dermatologist can give a proper "
    "read on them — this is a general visual observation, not a diagnosis."
)


@registry.register(
    id="2.3_hyperpigmentation",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _CHECK_PATCHES)
    if not has_data:
        raw_value = {"has_skin_data": False, "max_deviation": None, "region": None}
        display_value = {"severity": None, "finding": "not assessed (no skin data)"}
        return raw_value, display_value

    l_values = {name: samples[name].mean_l for name in _CHECK_PATCHES}
    sorted_l = sorted(l_values.values())
    mid = len(sorted_l) // 2
    median_l = sorted_l[mid] if len(sorted_l) % 2 else (sorted_l[mid - 1] + sorted_l[mid]) / 2

    # Only darker-than-median deviations count as hyperpigmentation —
    # a patch lighter than the rest isn't a dark spot.
    deviations = {name: median_l - l for name, l in l_values.items() if l < median_l}
    if not deviations:
        raw_value = {"has_skin_data": True, "max_deviation": 0.0, "region": None, "severity": "none"}
        display_value = {"severity": "none", "finding": "no notable dark spots detected"}
        return raw_value, display_value

    region, max_deviation = max(deviations.items(), key=lambda kv: kv[1])

    if max_deviation < 7:
        severity = "none"
    elif max_deviation < 17:
        severity = "mild"
    elif max_deviation < 27:
        severity = "moderate"
    else:
        severity = "notable"

    raw_value = {
        "has_skin_data": True,
        "max_deviation": max_deviation,
        "region": region,
        "severity": severity,
    }

    if severity == "none":
        display_value: dict[str, Any] = {"severity": "none", "finding": "no notable dark spots detected"}
    else:
        display_value = {
            "severity": severity,
            "finding": f"{severity} darker patches visible, most notably near the {region.replace('_', ' ')}",
        }
        if severity in ("moderate", "notable"):
            display_value["note"] = _DERMATOLOGIST_NOTE
    return raw_value, display_value
