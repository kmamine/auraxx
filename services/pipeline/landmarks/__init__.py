"""Deliberately does NOT import .extractor here — that module pulls in
mediapipe/opencv, and most of this codebase (measurement/recommendation
unit tests in particular) only needs the plain dataclasses below. Import
`from services.pipeline.landmarks.extractor import extract_landmark_set`
explicitly wherever real extraction is needed (workers)."""

from .types import LandmarkSet, Point2D

__all__ = ["LandmarkSet", "Point2D"]
