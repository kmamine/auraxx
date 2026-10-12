"""Shared geometry helpers for Layer A measurement modules — pure math,
no CV/model dependencies, fully unit-testable with synthetic points."""

from __future__ import annotations

import math

from ..landmarks.types import Point2D


def distance(a: Point2D, b: Point2D) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def midpoint(a: Point2D, b: Point2D) -> Point2D:
    return Point2D(x=(a.x + b.x) / 2, y=(a.y + b.y) / 2)


def angle_degrees(a: Point2D, vertex: Point2D, b: Point2D) -> float:
    """Angle a-vertex-b in degrees, measured at `vertex`."""
    v1 = (a.x - vertex.x, a.y - vertex.y)
    v2 = (b.x - vertex.x, b.y - vertex.y)
    mag1 = math.hypot(*v1)
    mag2 = math.hypot(*v2)
    if mag1 == 0 or mag2 == 0:
        return 0.0
    cos_theta = (v1[0] * v2[0] + v1[1] * v2[1]) / (mag1 * mag2)
    cos_theta = max(-1.0, min(1.0, cos_theta))
    return math.degrees(math.acos(cos_theta))
