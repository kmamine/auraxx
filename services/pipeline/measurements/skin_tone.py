"""SPEC.md 2.1 — Skin Tone & Undertone.

Layer A measurement node. Averages CIELAB L*/a*/b* across the forehead
and both cheek skin patches (services/pipeline/landmarks/extractor.py's
`skin_samples` — SPEC's own "cheeks, forehead" sampling choice; under-eye
and chin are deliberately excluded here since they carry their own
separate conditions — see under_eye.py, 2.6 — that would skew a general
tone/undertone reading). Reports "not assessed" if no skin samples exist
at all (e.g. a LandmarkSet built before this existed, or a test fixture
that doesn't care about skin).

CALIBRATION NOTE: provisional, same caveat as the rest of this file's
skin-condition siblings — see CLAUDE.md for the real-photo run this was
checked against (AFLW2000-3D is a curated/idealized sample, not
demographically representative, and SPEC's own "lighting normalization...
required for accuracy" isn't implemented — no white-balance correction
against a neutral anchor, just the raw photo's color as submitted).
Undertone is simplified from SPEC's "a*/b* balance" description into a
single combined warmth score (mean_a + mean_b) rather than separately
weighting the two channels — a reasonable first pass, not a colorimetric
standard.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_TONE_PATCHES = ("forehead", "cheek_left", "cheek_right")


@registry.register(
    id="2.1_skin_tone",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _TONE_PATCHES)
    if not has_data:
        raw_value = {"has_skin_data": False, "mean_l": None, "mean_a": None, "mean_b": None}
        display_value = {"tone": "not assessed (no skin data)", "undertone": "not assessed (no skin data)"}
        return raw_value, display_value

    patches = [samples[name] for name in _TONE_PATCHES]
    mean_l = sum(p.mean_l for p in patches) / len(patches)
    mean_a = sum(p.mean_a for p in patches) / len(patches)
    mean_b = sum(p.mean_b for p in patches) / len(patches)

    if mean_l < 45:
        tone = "deep"
    elif mean_l < 55:
        tone = "medium-deep"
    elif mean_l < 65:
        tone = "medium"
    elif mean_l < 75:
        tone = "light-medium"
    else:
        tone = "light"

    warmth_score = mean_a + mean_b
    if warmth_score > 26:
        undertone = "warm"
    elif warmth_score < 18:
        undertone = "cool"
    else:
        undertone = "neutral"

    raw_value = {
        "has_skin_data": True,
        "mean_l": mean_l,
        "mean_a": mean_a,
        "mean_b": mean_b,
        "warmth_score": warmth_score,
        "tone": tone,
        "undertone": undertone,
    }
    display_value = {"tone": tone, "undertone": undertone}
    return raw_value, display_value
