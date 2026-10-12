"""Shared landmark data structure every measurement module reads from.

One LandmarkSet is built per AnalysisSession (from one or more photos —
frontal at minimum, profile optionally per SPEC.md's general pipeline
assumption) and is the single upstream artifact for all Layer A modules.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Point2D:
    x: float
    y: float


@dataclass(frozen=True)
class SkinPatchStats:
    """Precomputed stats for one small landmark-anchored skin patch —
    see services/pipeline/landmarks/extractor.py for how these are
    sampled and mediapipe_points.py's SKIN_SAMPLE_INDICES for which
    points anchor them. Keeping this precomputed (rather than handing
    raw pixels to measurement modules) is what lets SPEC.md §2's skin
    modules stay as CV-dependency-free as Phase 1's geometry modules —
    they consume plain floats, same as landmark points, see CLAUDE.md's
    architecture notes on why that separation matters.
    """

    mean_l: float  # CIELAB L* (lightness), ~0-100
    mean_a: float  # CIELAB a* (green-red), roughly -128..127
    mean_b: float  # CIELAB b* (blue-yellow), roughly -128..127
    texture_variance: float  # grayscale Laplacian variance of the patch — local roughness proxy


@dataclass(frozen=True)
class LandmarkSet:
    points: dict[str, Point2D]  # named landmark id -> normalized coordinate
    face_width_reference: float  # normalization reference (e.g. bizygomatic width)
    extraction_model: str  # e.g. "mediapipe-face-mesh"
    extraction_model_version: str
    has_profile_view: bool = False
    # Named skin-patch color/texture samples (forehead, cheek_left/right,
    # under_eye_left/right, chin) — SPEC.md §2's only non-geometric input.
    # Empty for any LandmarkSet built before this existed, or in a test
    # fixture that doesn't care about it; §2 modules handle a missing key
    # the same way Phase 2 modules handle a missing profile photo —
    # report "not assessed", never guess.
    skin_samples: dict[str, SkinPatchStats] = field(default_factory=dict)

    def points_as_json(self) -> dict[str, dict[str, float]]:
        """For persisting into LandmarkSet.points (JSONB) — see apps/api/app/models.py."""
        return {name: {"x": p.x, "y": p.y} for name, p in self.points.items()}

    @classmethod
    def points_from_json(cls, raw: dict[str, dict[str, float]]) -> dict[str, Point2D]:
        return {name: Point2D(x=v["x"], y=v["y"]) for name, v in raw.items()}

    def skin_samples_as_json(self) -> dict[str, dict[str, float]]:
        """For persisting into LandmarkSet.skin_samples (JSONB) — see apps/api/app/models.py."""
        return {
            name: {"mean_l": s.mean_l, "mean_a": s.mean_a, "mean_b": s.mean_b, "texture_variance": s.texture_variance}
            for name, s in self.skin_samples.items()
        }

    @classmethod
    def skin_samples_from_json(cls, raw: dict[str, dict[str, float]]) -> dict[str, SkinPatchStats]:
        return {
            name: SkinPatchStats(
                mean_l=v["mean_l"], mean_a=v["mean_a"], mean_b=v["mean_b"], texture_variance=v["texture_variance"]
            )
            for name, v in raw.items()
        }
