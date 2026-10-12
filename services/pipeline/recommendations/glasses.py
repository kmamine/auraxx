"""SPEC.md 5.1 — Glasses Frame Shape Recommendation.

Layer B recommendation node. Primary driver is face shape (1.1) —
contrast-based frame guidance consistent with standard opticians'/stylists'
advice (SPEC's own example: angular face → rounder frames for contrast;
round face → angular frames for contrast) — refined by cheekbone
prominence (1.4) and forehead ratio (1.2).
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_FRAME_RULES: dict[str, list[str]] = {
    "round": ["angular/rectangular frames", "wayfarer", "geometric frames"],
    "square": ["round frames", "oval frames", "aviator"],
    "oval": ["most frame shapes", "square", "round", "cat-eye"],
    "heart": ["bottom-heavy or rimless frames", "round", "oval"],
    "diamond": ["cat-eye", "oval", "rimless"],
    "oblong": ["oversized round or square frames", "frames with decorative/thicker temples"],
    "triangle": ["cat-eye", "browline frames (adds emphasis to the upper face)"],
}


@registry.register(
    id="5.1_glasses_frames",
    kind=NodeKind.RECOMMENDATION,
    requires=("1.1_face_shape", "1.2_forehead_ratio", "1.4_cheekbone"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    face_shape = inputs["1.1_face_shape"]["category"]
    forehead_band = inputs["1.2_forehead_ratio"]["band"]
    cheekbone_prominence = inputs["1.4_cheekbone"]["prominence"]

    frame_shapes = _FRAME_RULES.get(face_shape, _FRAME_RULES["oval"])
    rationale = (
        f"Your face reads as {face_shape} — frames with a contrasting "
        "silhouette commonly read as balanced against that shape."
    )

    notes: list[str] = []
    if cheekbone_prominence == "high and prominent":
        notes.append(
            "Frames no wider than your cheekbones tend to avoid competing "
            "with your cheekbone line."
        )
    if forehead_band == "tall":
        notes.append(
            "Frames with more visual weight along the top (thicker or "
            "decorative upper rims) commonly balance a taller forehead."
        )

    return {
        "recommended_frame_shapes": frame_shapes[:3],
        "rationale": rationale,
        "notes": notes,
    }
