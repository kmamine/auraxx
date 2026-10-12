"""Shared landmark data structure every measurement module reads from.

One LandmarkSet is built per AnalysisSession (from one or more photos —
frontal at minimum, profile optionally per SPEC.md's general pipeline
assumption) and is the single upstream artifact for all Layer A modules.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Point2D:
    x: float
    y: float


@dataclass(frozen=True)
class LandmarkSet:
    points: dict[str, Point2D]  # named landmark id -> normalized coordinate
    face_width_reference: float  # normalization reference (e.g. bizygomatic width)
    extraction_model: str  # e.g. "mediapipe-face-mesh"
    extraction_model_version: str
    has_profile_view: bool = False

    def points_as_json(self) -> dict[str, dict[str, float]]:
        """For persisting into LandmarkSet.points (JSONB) — see apps/api/app/models.py."""
        return {name: {"x": p.x, "y": p.y} for name, p in self.points.items()}

    @classmethod
    def points_from_json(cls, raw: dict[str, dict[str, float]]) -> dict[str, Point2D]:
        return {name: Point2D(x=v["x"], y=v["y"]) for name, v in raw.items()}
