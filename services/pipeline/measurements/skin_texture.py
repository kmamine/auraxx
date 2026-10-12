"""SPEC.md 2.5 — Skin Texture / Smoothness / Pore Visibility.

Layer A measurement node. Averages the grayscale Laplacian-variance
texture score (services/pipeline/landmarks/extractor.py's
`SkinPatchStats.texture_variance`) across the forehead and both cheek
patches — the same high-frequency-content technique
services/pipeline/validation/photo_quality.py already uses for blur
rejection, applied here to local skin roughness instead of whole-photo
focus. Higher local variance within a small skin patch reads as more
visible texture/pores; this is a coarse proxy, not the frequency-domain
or local-binary-pattern analysis SPEC describes, and conflates "rough
skin texture" with "photo sharpness/noise" to some degree — a sharper
camera or more in-focus patch will also read as higher variance even on
genuinely smooth skin. Flagged as a real limitation, not silently
assumed away.

CALIBRATION NOTE: provisional — see CLAUDE.md for the real-photo
calibration run.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry

_TEXTURE_PATCHES = ("forehead", "cheek_left", "cheek_right")


@registry.register(
    id="2.5_skin_texture",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    samples = landmark_set.skin_samples

    has_data = all(name in samples for name in _TEXTURE_PATCHES)
    if not has_data:
        raw_value = {"has_skin_data": False, "mean_texture_variance": None, "category": None}
        display_value = {"texture": "not assessed (no skin data)"}
        return raw_value, display_value

    mean_variance = sum(samples[name].texture_variance for name in _TEXTURE_PATCHES) / len(_TEXTURE_PATCHES)

    if mean_variance < 25:
        category = "smooth"
    elif mean_variance < 60:
        category = "some visible texture"
    else:
        category = "more visible texture/pores"

    raw_value = {"has_skin_data": True, "mean_texture_variance": mean_variance, "category": category}
    display_value = {"texture": category}
    return raw_value, display_value
