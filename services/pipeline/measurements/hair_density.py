"""SPEC.md 3.1 — Hair Density / Type. Real classifier is Phase 4 work.

Layer A measurement node. Registered as a structural placeholder — per
the architecture plan section 6, the Phase 1 beard-recommendation graph
(4.1) declares hair density as an input, so this always returns a
neutral 'medium' density (flagged via `placeholder: True` in raw_value)
to keep that graph computable end-to-end before the real trained
curl/texture classifier exists. Replace `compute()` in Phase 4 — do not
build recommendation logic that assumes this value is real.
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
    raw_value = {"density": "medium", "placeholder": True}
    display_value = {"density": "medium"}
    return raw_value, display_value
