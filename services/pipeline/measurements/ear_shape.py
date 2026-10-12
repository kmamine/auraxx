"""SPEC.md 1.6 — Ear Shape & Size. Not buildable with the current
pipeline — this is a hard model-capability gap, not a calibration one.

Layer A measurement node, registered but stubbed. Confirmed via direct
inspection (rendering all 478 points MediaPipe's FaceLandmarker produces
on a real photo with a clearly visible ear, then checking the region
right around the ear) that the model has no landmarks on the ear itself
— the mesh stops at the jaw/cheek boundary. Unlike the rest of Phase 1/2
(where "stub" usually means "needs threshold calibration" or "needs a
different photo"), this needs an entirely different, dedicated
ear-detection/landmark model that isn't in the stack — a real sub-project
on its own, not a quick addition once the right photo exists.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import LANDMARK_SET_INPUT, NodeKind, Visibility, registry


@registry.register(
    id="1.6_ear_shape",
    kind=NodeKind.MEASUREMENT,
    requires=(LANDMARK_SET_INPUT,),
    visibility=Visibility.PUBLIC,
)
def compute(inputs: Mapping[str, Any]) -> tuple[Any, Any]:
    raise NotImplementedError(
        "SPEC.md 1.6 ear shape needs a dedicated ear-detection model — "
        "MediaPipe Face Mesh has no ear landmarks at all (confirmed by "
        "direct inspection, see this module's docstring), not a "
        "threshold-tuning or missing-photo gap like the rest of Phase 2."
    )
