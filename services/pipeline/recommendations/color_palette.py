"""SPEC.md 6.1 — Seasonal Color Palette.

Layer B recommendation node. SPEC's own structure has a "Computation"/
"Output" step (classify into a seasonal bucket) feeding a "Recommendation
mapping" (clothing/makeup colors) — registered as a single RECOMMENDATION
node whose output bundles both, same precedent as 4.1_beard_shape/
5.1_glasses_frames (SPEC gives those no separate measurement stage
either). Consumes skin tone/undertone (2.1), hair color (2.8), and eye
color (2.9) — exactly SPEC's own three listed inputs.

Classification is a deliberately simplified 4-season model (Spring/
Summer/Autumn/Winter), not the full nuance of real seasonal color
analysis (which also weighs value, chroma, and contrast far more
precisely than this does) — SPEC itself only asks for "a standard
seasonal color analysis bucket (e.g. ... 4-season system)", not a
specific algorithm. Rule: undertone drives the warm/cool split
(Spring/Autumn vs. Summer/Winter), skin tone depth picks the specific
season within that split. A neutral undertone falls back to a
hair/skin-contrast check (dark hair + light skin, or the reverse, reads
"Winter"; low contrast reads "Summer") as a coarse proxy for "soft vs.
cool-contrast," not real colorimetric contrast analysis.

CALIBRATION NOTE: provisional, same caveat as 2.1/2.8/2.9's own
calibration notes — this compounds the uncertainty of all three inputs,
so treat the resulting season as a loose starting point, not a
confident classification.
"""

from __future__ import annotations

from typing import Any, Mapping

from ..engine import NodeKind, registry

_PALETTE_COLORS = {
    "Spring": ["coral", "peach", "warm ivory", "golden yellow", "turquoise"],
    "Summer": ["soft blue", "lavender", "rose pink", "powder blue", "soft gray"],
    "Autumn": ["olive", "rust", "mustard", "terracotta", "deep teal"],
    "Winter": ["true red", "emerald", "royal blue", "black", "pure white"],
}

_DEEP_TONES = ("deep", "medium-deep")
_LIGHT_HAIR = ("blonde", "light brown", "gray/white", "red/auburn")


def _season(tone: str, undertone: str, hair_color: str) -> str:
    if undertone == "warm":
        return "Spring" if tone in ("light", "light-medium") else "Autumn"
    if undertone == "cool":
        return "Summer" if tone in ("light", "light-medium") else "Winter"
    # neutral undertone -- fall back to a coarse hair/skin contrast proxy
    high_contrast = (tone in _DEEP_TONES and hair_color in _LIGHT_HAIR) or (
        tone in ("light", "light-medium") and hair_color in ("black", "dark brown")
    )
    return "Winter" if high_contrast else "Summer"


@registry.register(
    id="6.1_color_palette",
    kind=NodeKind.RECOMMENDATION,
    requires=("2.1_skin_tone", "2.8_hair_color", "2.9_eye_color"),
)
def compute(inputs: Mapping[str, Any]) -> Any:
    skin = inputs["2.1_skin_tone"]
    hair = inputs["2.8_hair_color"]
    eye = inputs["2.9_eye_color"]

    if skin.get("tone") in (None, "not assessed (no skin data)") or hair.get("color") in (
        None,
        "not assessed (no hair data)",
    ):
        return {
            "palette": "not assessed (insufficient skin/hair data)",
            "example_colors": [],
            "suggestions": [],
            "rationale": None,
        }

    season = _season(skin["tone"], skin["undertone"], hair["color"])
    colors = _PALETTE_COLORS[season]

    return {
        "palette": season,
        "example_colors": colors,
        "rationale": (
            f"Your {skin['undertone']} undertone and {skin['tone']} tone, alongside {hair['color']} hair"
            f"{' and ' + eye['color'] + ' eyes' if eye.get('color') not in (None, 'not assessed (no eye data)') else ''}, "
            f"commonly reads well in a '{season}' palette."
        ),
        "suggestions": [
            f"Clothing in shades like {', '.join(colors[:3])} tends to complement this palette.",
            "For makeup, lean toward the same warm/cool family as the palette above for blush and lip color.",
        ],
    }
