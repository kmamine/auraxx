"""SPEC.md 6.3 — Age-Appropriate Styling Bracket. Not buildable with the
current pipeline — this is a model-capability gap, not a calibration one,
same category as 1.6 ear shape.

Layer A measurement node, registered but stubbed. SPEC's own computation
is explicit: "Age-bracket estimation via a standard age-estimation
model" — this pipeline has no trained age-estimation model, only
geometric landmarks and the patch-sampling CIELAB/texture stats §2/§6.1
use. Guessing an age bracket from pure face geometry (e.g. some ratio of
measurements already computed for other purposes) would be exactly the
kind of fabricated, weak-signal shortcut CLAUDE.md says this project
avoids — facial geometry alone is a poor age proxy, and a wrong guess
here is reputationally costly in a way a wrong hair-color guess isn't.
Real support needs a dedicated age-estimation model, a real sub-project
on its own, not a quick addition.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry


@registry.register(
    id="6.3_age_bracket",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    raise NotImplementedError(
        "SPEC.md 6.3 age-appropriate styling bracket needs a dedicated age-estimation model -- "
        "this pipeline has no trained model, and estimating age from pure landmark geometry would "
        "be an unreliable, fabricated signal (see this module's docstring), not a threshold-tuning "
        "gap like most of the rest of this codebase."
    )
