"""Skincare Routine Recommendation Engine — consolidates SPEC.md 2.2-2.6.

Layer B recommendation node. SPEC.md never assigns this its own section
number — 2.2 (acne), 2.3 (hyperpigmentation), 2.4 (redness), 2.5
(texture), and 2.6 (under-eye) each independently say their mapping is
"skincare routine suggestions", the same pattern 4.1_beard_shape and
5.1_glasses_frames follow for their own sections. `2.7_skincare_routine`
is this project's own id for that consolidation, not a SPEC-assigned
number — picked to read as "the §2 recommendation" the same way 4.1/5.1
read as "the §4/§5 recommendation". Skin tone (2.1) deliberately isn't
consumed here — SPEC maps it to clothing/makeup color palette (§6.1,
unbuilt), a different recommendation than a skincare routine.

CLAUDE.md principle 7: every note here is descriptive/product-oriented,
never diagnostic, and reuses each measurement's own dermatologist-note
wording verbatim when a finding was moderate/notable, rather than
re-deriving separate language that could drift from it.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_BASE_ROUTINE = "A gentle cleanser, daily moisturizer, and daily SPF are a solid baseline regardless of the above."


@registry.register(
    id="2.7_skincare_routine",
    kind=NodeKind.RECOMMENDATION,
    requires=("2.2_acne", "2.3_hyperpigmentation", "2.4_redness", "2.5_skin_texture", "2.6_under_eye"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    acne = inputs["2.2_acne"]
    hyperpigmentation = inputs["2.3_hyperpigmentation"]
    redness = inputs["2.4_redness"]
    texture = inputs["2.5_skin_texture"]
    under_eye = inputs["2.6_under_eye"]

    suggestions: list[str] = []
    dermatologist_notes: list[str] = []

    if acne.get("severity") not in (None, "none"):
        suggestions.append("Non-comedogenic cleansers and moisturizers tend to work well here.")
        if "note" in acne:
            dermatologist_notes.append(acne["note"])

    if hyperpigmentation.get("severity") not in (None, "none"):
        suggestions.append(
            "Brightening ingredients (e.g. vitamin C, niacinamide) and consistent sun protection can help even tone over time."
        )
        if "note" in hyperpigmentation:
            dermatologist_notes.append(hyperpigmentation["note"])

    if redness.get("severity") not in (None, "minimal"):
        suggestions.append(
            "Soothing ingredients (e.g. centella, niacinamide) and a green-tinted color corrector under makeup can help balance this out."
        )
        if "note" in redness:
            dermatologist_notes.append(redness["note"])

    if texture.get("texture") == "more visible texture/pores":
        suggestions.append("Gentle, regular exfoliation and pore-minimizing products can help with texture over time.")
    elif texture.get("texture") == "some visible texture":
        suggestions.append("A gentle exfoliant once or twice a week can help with texture.")

    if under_eye.get("category") not in (None, "minimal"):
        suggestions.append("An eye cream with caffeine or vitamin K, plus a brightening concealer, are common go-tos for this area.")
        if "note" in under_eye:
            dermatologist_notes.append(under_eye["note"])

    notes = list(dict.fromkeys(dermatologist_notes))  # dedupe, preserve order -- same wording can repeat across findings

    return {
        "routine": _BASE_ROUTINE,
        "suggestions": suggestions,
        "notes": notes,
    }
