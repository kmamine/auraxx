"""SPEC.md 4.1 — Beard Shape Recommendation Engine.

Layer B recommendation node. Primary driver is jaw shape (1.3), refined
by hair density (3.1, currently a Phase 1 placeholder — see
measurements/hair_density.py), facial symmetry (1.5, internal-only —
consumed here for its qualitative band, never exposed further), and chin
projection (1.7 — SPEC.md's own wording: chin's output is "used alongside
1.3, not standalone" and explicitly maps to "refines beard fullness
recommendation"). Follows CLAUDE.md principle 2 (correlational, not
diagnostic language) and principle 1 (recommendation always ships with
the measurement it's grounded in, surfaced via `rationale`).
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_BEARD_BY_JAW_SHAPE: dict[str, dict[str, str]] = {
    "round": {
        "shape": "squared-off, with a defined, sharper cheek line",
        "rationale": (
            "A rounded jaw tends to read with more structure when the beard "
            "adds angularity along the cheek and jaw line."
        ),
    },
    "square": {
        "shape": "rounded beard line, softly tapered at the jaw corners",
        "rationale": (
            "A square/angular jaw already has strong definition — a rounder "
            "beard line softens it; keep it closer-shaved instead if you'd "
            "rather keep the angularity."
        ),
    },
    "tapered": {
        "shape": "fuller through the chin, tapered at the sides",
        "rationale": (
            "A tapered jaw commonly works well with added width/fullness at "
            "the chin to balance the narrower jawline."
        ),
    },
    "pointed": {
        "shape": "fuller, rounded coverage at the chin point",
        "rationale": (
            "A pointed chin tends to read softer with rounded fullness at "
            "the chin rather than a sharply trimmed point."
        ),
    },
}


@registry.register(
    id="4.1_beard_shape",
    kind=NodeKind.RECOMMENDATION,
    requires=("1.1_face_shape", "1.3_jaw_shape", "1.5_symmetry", "1.7_chin", "3.1_hair_density"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    jaw_shape = inputs["1.3_jaw_shape"]["category"]
    hair_density = inputs["3.1_hair_density"]["density"]
    symmetry_band = inputs["1.5_symmetry"]["band"]
    chin_projection = inputs["1.7_chin"]["projection"]

    base = _BEARD_BY_JAW_SHAPE.get(jaw_shape, _BEARD_BY_JAW_SHAPE["tapered"])

    notes: list[str] = []
    if hair_density == "fine/thin-reading":
        notes.append(
            "With finer/thinner growth, a shorter, well-groomed length "
            "commonly reads fuller than longer growth."
        )
    if symmetry_band in ("moderate", "high"):
        notes.append(
            "Your features read with some natural asymmetry — a side part "
            "or slightly asymmetric beard line can work with that rather "
            "than against it; favoring a consistent camera angle in photos "
            "helps too."
        )
    if chin_projection == "weaker projection":
        notes.append(
            "A less-projected chin commonly reads with more visual balance "
            "when the beard adds fuller coverage right at the chin."
        )
    elif chin_projection == "strong projection":
        notes.append(
            "A strongly projected chin already reads with definition — both "
            "a closer-trimmed, defined beard and a fuller one work here."
        )

    return {
        "beard_shape": base["shape"],
        "rationale": base["rationale"],
        "notes": notes,
    }
