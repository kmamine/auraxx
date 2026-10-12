"""SPEC.md 6.1a — Feature Distinctiveness & Attention Level (reframed
from "Facial Averageness"/"Attractiveness").

Layer B recommendation node. SPEC's real computation is "distance of
the client's normalized landmark ratio vector from a demographic-matched
reference mean" — this pipeline has no demographic-matched reference
population (no labeled demographic data anywhere in this project), so
building that literally would mean fabricating a "mean" from whatever
photos happen to be in data/test-photos/, which is exactly the kind of
weak-signal shortcut CLAUDE.md avoids. What this does instead: flags a
feature as "distinctive" only when its own classification already landed
in a category this pipeline's measurements treat as less common (not
"oval" face shape, not "round"/"tapered" jaw, or a "high"/"moderate"
symmetry band) — a coarse, frankly weak proxy for real demographic
distance, documented as such, not dressed up as more rigorous than it
is. Never computed into a displayed number either way, per SPEC.

Requires a client-stated goal (`client_preference:attention_goal`, one
of "stand_out"/"blend_in"/"keep_as_is") — with none given, this reports
only that a goal is needed and asserts no direction, per SPEC's "never
asserts which direction a client should want."
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_COMMON_FACE_SHAPES = ("oval",)
_COMMON_JAW_SHAPES = ("round", "tapered")
_COMMON_SYMMETRY_BANDS = ("low",)

_STAND_OUT_NOTES = [
    "Bolder, higher-contrast colors and a more structured silhouette tend to draw the eye.",
    "Makeup that plays up your more distinctive feature(s) (see below) reads as intentional rather than accidental.",
]
_BLEND_IN_NOTES = [
    "Muted, lower-contrast colors and a looser, less fitted silhouette tend to read as lower-key.",
    "Minimal makeup and a hairstyle that doesn't draw extra focus to your more distinctive feature(s) can help here.",
]


@registry.register(
    id="6.1a_feature_distinctiveness",
    kind=NodeKind.RECOMMENDATION,
    requires=("1.1_face_shape", "1.3_jaw_shape", "1.5_symmetry", "client_preference:attention_goal"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    face_shape = inputs["1.1_face_shape"]["category"]
    jaw_shape = inputs["1.3_jaw_shape"]["category"]
    symmetry_band = inputs["1.5_symmetry"]["band"]
    goal = inputs["client_preference:attention_goal"]

    distinctive_features: list[str] = []
    if face_shape not in _COMMON_FACE_SHAPES:
        distinctive_features.append(f"your {face_shape} face shape")
    if jaw_shape not in _COMMON_JAW_SHAPES:
        distinctive_features.append(f"your {jaw_shape} jawline")
    if symmetry_band not in _COMMON_SYMMETRY_BANDS:
        distinctive_features.append("your natural asymmetry")

    if goal is None:
        return {
            "status": "awaiting your preference",
            "rationale": (
                "This is only used to inform a styling choice you make, not a verdict on your face — "
                "let us know if you'd rather draw more attention, less attention, or keep things as-is."
            ),
            "suggestions": [],
        }

    if goal == "stand_out":
        notes = list(_STAND_OUT_NOTES)
    elif goal == "blend_in":
        notes = list(_BLEND_IN_NOTES)
    else:  # keep_as_is
        notes = ["Your current styling already reads as a good match for keeping things as-is."]

    rationale = (
        f"Based on {', '.join(distinctive_features)}" if distinctive_features else "Your features read fairly balanced/common"
    ) + f", here's what tends to work for a '{goal.replace('_', ' ')}' goal."

    return {"status": goal, "rationale": rationale, "suggestions": notes}
