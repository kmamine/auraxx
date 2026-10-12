"""SPEC.md 6.2 — Gendered Styling Tendency.

Layer B recommendation node. Combines face shape (1.1), jaw shape (1.3),
and cheekbone prominence (1.4) into a simple +/-1-per-signal weighted
score (square/diamond face or jaw, or prominent cheekbones -> more
"structured"; round/heart face or jaw, or subtle cheekbones -> more
"soft"; everything else neutral), banded into SPEC's three qualitative
levels — never a numeric score shown to the user (CLAUDE.md principle 2/
SPEC's own explicit "no 1-10 or percentage grade").

Requires a client-stated goal (`client_preference:presentation_goal`,
one of "more_structured"/"more_soft"/"keep_as_is") for any directional
suggestion — with none given, reports only the current band
descriptively, per SPEC's "always paired with a client-selected goal...
rather than an unprompted verdict."
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_STRUCTURED_FACE_SHAPES = ("square", "diamond")
_SOFT_FACE_SHAPES = ("round", "heart")
_STRUCTURED_JAW_SHAPES = ("square",)
_SOFT_JAW_SHAPES = ("round", "pointed")


def _score(face_shape: str, jaw_shape: str, cheekbone_prominence: str) -> int:
    score = 0
    if face_shape in _STRUCTURED_FACE_SHAPES:
        score += 1
    elif face_shape in _SOFT_FACE_SHAPES:
        score -= 1
    if jaw_shape in _STRUCTURED_JAW_SHAPES:
        score += 1
    elif jaw_shape in _SOFT_JAW_SHAPES:
        score -= 1
    if cheekbone_prominence == "high and prominent":
        score += 1
    elif cheekbone_prominence == "subtle":
        score -= 1
    return score


def _band(score: int) -> str:
    if score >= 2:
        return "leans moderately structured"
    if score <= -2:
        return "leans moderately soft"
    return "currently reads as balanced"


_TOWARD_STRUCTURED = [
    "Shorter, more textured haircuts and sharper lines (fades, defined parts) tend to add structure.",
    "A fuller or more defined beard shape can add angularity -- see the beard recommendation above.",
    "Structured tailoring (sharper shoulders, straighter lines) and bolder colors read more structured.",
]
_TOWARD_SOFT = [
    "Softer, longer layers and rounder haircut lines tend to read softer.",
    "A trimmed-close or clean-shaven look softens the jawline's visual weight.",
    "Looser silhouettes, softer fabrics, and muted colors read softer.",
]


@registry.register(
    id="6.2_gendered_styling",
    kind=NodeKind.RECOMMENDATION,
    requires=("1.1_face_shape", "1.3_jaw_shape", "1.4_cheekbone", "client_preference:presentation_goal"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    face_shape = inputs["1.1_face_shape"]["category"]
    jaw_shape = inputs["1.3_jaw_shape"]["category"]
    cheekbone_prominence = inputs["1.4_cheekbone"]["prominence"]
    goal = inputs["client_preference:presentation_goal"]

    band = _band(_score(face_shape, jaw_shape, cheekbone_prominence))

    if goal is None:
        return {"current_presentation": band, "suggestions": []}

    if goal == "more_structured":
        suggestions = list(_TOWARD_STRUCTURED)
    elif goal == "more_soft":
        suggestions = list(_TOWARD_SOFT)
    else:  # keep_as_is
        suggestions = [f"Your current styling already reinforces how your features currently read ({band})."]

    return {"current_presentation": band, "suggestions": suggestions}
