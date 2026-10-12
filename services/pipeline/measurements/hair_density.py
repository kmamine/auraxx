"""SPEC.md 3.1 — Hair Density / Type.

Layer A measurement node. SPEC splits this into two sub-signals:
apparent *density/thickness* (computable via "texture/edge-density
analysis over the hair region mask") and *curl pattern* ("via a trained
model on hair-region crops"). Density is implemented for real below,
using the hair patch's grayscale Laplacian-variance texture score
(`landmark_set.skin_samples["hair"]` — see
services/pipeline/landmarks/extractor.py's hair-patch sampling, added
for SPEC §6.1 and reused here). **Curl pattern is not implemented** — no
trained model exists in this pipeline, and guessing curl from a single
small texture-variance number would be exactly the kind of fabricated
weak-signal shortcut this project avoids (CLAUDE.md). Honest partial
gap, same category as 1.6 ear shape and 2.6's puffiness —
`raw_value["curl_assessed"]` is always `False`.

DIRECTION ASSUMPTION (unverified): higher local texture variance in the
hair patch is read here as *denser-reading* hair (more individual
strand-edge transitions resolved at this camera resolution), lower as
*finer/thinner-reading*. This is a reasonable, SPEC-consistent
assumption ("edge-density analysis"), not something confirmed against
ground-truth density labels — there's no hair-density-labeled dataset
available to verify the direction against, unlike e.g. acne/
hyperpigmentation's self-evident single-bucket calibration failure.
Revisit if real user feedback suggests the bands read backwards.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry


@registry.register(
    id="3.1_hair_density",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    landmark_set = inputs[LANDMARK_SET_INPUT]
    hair_patch = landmark_set.skin_samples.get("hair")

    if hair_patch is None:
        raw_value = {"has_hair_data": False, "texture_variance": None, "density": None, "curl_assessed": False}
        display_value = {"density": "not assessed (no hair data)"}
        return raw_value, display_value

    texture_variance = hair_patch.texture_variance
    if texture_variance < 60:
        density = "fine/thin-reading"
    elif texture_variance < 200:
        density = "medium"
    else:
        density = "thick/dense-reading"

    raw_value = {
        "has_hair_data": True,
        "texture_variance": texture_variance,
        "density": density,
        "curl_assessed": False,
    }
    display_value = {"density": density}
    return raw_value, display_value
