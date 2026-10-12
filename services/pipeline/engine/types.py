"""Core types for the measurement/recommendation DAG.

Mirrors SPEC.md's own two-layer split:
  - Layer A (measurement nodes, SPEC sections 1-3): derive directly from a
    LandmarkSet / photo region. Never depend on another measurement node.
  - Layer B (recommendation nodes, SPEC sections 4-6): consume a declared
    subset of Layer A outputs (never raw landmarks/photos directly), plus
    optionally a client-provided preference (e.g. SPEC 6.1a/6.2's
    "stand out vs blend in" choice).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Mapping


class NodeKind(str, Enum):
    MEASUREMENT = "measurement"
    RECOMMENDATION = "recommendation"


class Visibility(str, Enum):
    """Only meaningful for MEASUREMENT nodes.

    PUBLIC values may be serialized into a client-facing report.
    INTERNAL_ONLY values (e.g. SPEC 1.5 facial symmetry) may only be
    consumed by other DAG nodes, never serialized to the client directly.
    """

    PUBLIC = "public"
    INTERNAL_ONLY = "internal_only"


# Pseudo-input ids a node may declare in `requires` that are not other node
# ids: the shared landmark set, or a session-level client preference (SPEC
# 6.1a "stand out/blend in", 6.2 "shift toward X/stay as-is").
LANDMARK_SET_INPUT = "landmark_set"
CLIENT_PREFERENCE_PREFIX = "client_preference:"


@dataclass(frozen=True)
class NodeSpec:
    """A single measurement or recommendation module registered with the DAG."""

    id: str  # matches the SPEC section number/slug, e.g. "1.3_jaw_shape"
    kind: NodeKind
    requires: tuple[str, ...]
    compute: Callable[[Mapping[str, Any]], Any]
    visibility: Visibility | None = None  # required for MEASUREMENT nodes

    def __post_init__(self) -> None:
        if self.kind is NodeKind.MEASUREMENT and self.visibility is None:
            raise ValueError(
                f"measurement node '{self.id}' must declare a visibility "
                "(public or internal_only) — see CLAUDE.md principle on "
                "never displaying raw scores by accident"
            )


@dataclass
class MeasurementResult:
    variable_id: str
    raw_value: Any
    display_value: Any | None
    visibility: Visibility


@dataclass
class RecommendationResult:
    recommendation_id: str
    output: Any
    input_measurement_ids: tuple[str, ...] = field(default_factory=tuple)
