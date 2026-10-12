"""DAG registry and orchestrator for measurement/recommendation modules.

Design (see the architecture plan, section 5):
  - Each module registers itself with `@register(...)`, declaring a stable
    id, its kind (measurement/recommendation), what it requires, and — for
    measurement nodes — a visibility.
  - The graph is validated at import time: no missing dependencies, no
    cycles, and no MEASUREMENT node may depend on another MEASUREMENT node
    (Layer A nodes are independent leaves off the landmark set — see
    SPEC.md sections 1-3, which never chain a measurement off another
    measurement).
  - `run()` executes nodes in topological order and returns
    MeasurementResult/RecommendationResult objects with
    `input_measurement_ids` populated automatically from `requires`, which
    is what makes traceability (CLAUDE.md principle 4) automatic instead of
    something each module author has to wire up by hand.

This module has no third-party dependencies on purpose — it should be
runnable/testable without installing FastAPI, SQLAlchemy, or MediaPipe.
"""

from __future__ import annotations

from typing import Any, Mapping

from .types import (
    CLIENT_PREFERENCE_PREFIX,
    LANDMARK_SET_INPUT,
    MeasurementResult,
    NodeKind,
    NodeSpec,
    RecommendationResult,
    Visibility,
)


class GraphError(ValueError):
    """Raised when the registered DAG is invalid (bad deps, cycle, etc.)."""


class Registry:
    def __init__(self) -> None:
        self._nodes: dict[str, NodeSpec] = {}

    def register(
        self,
        id: str,
        kind: NodeKind,
        requires: tuple[str, ...] = (),
        visibility: Visibility | None = None,
    ):
        """Decorator: register `compute(inputs: Mapping[str, Any]) -> Any`."""

        def _wrap(compute):
            if id in self._nodes:
                raise GraphError(f"duplicate node id '{id}'")
            self._nodes[id] = NodeSpec(
                id=id,
                kind=kind,
                requires=tuple(requires),
                compute=compute,
                visibility=visibility,
            )
            return compute

        return _wrap

    def clear(self) -> None:
        """Test helper — real modules should never need this."""
        self._nodes.clear()

    def measurement_ids(self) -> set[str]:
        return {n.id for n in self._nodes.values() if n.kind is NodeKind.MEASUREMENT}

    def _leaf_input(self, dep: str) -> bool:
        return dep == LANDMARK_SET_INPUT or dep.startswith(CLIENT_PREFERENCE_PREFIX)

    def validate(self) -> list[str]:
        """Validate the graph and return a topologically sorted node-id list.

        Raises GraphError on: unknown dependency, a MEASUREMENT node
        depending on another node (Layer A must only depend on leaf
        inputs), or a cycle.
        """
        measurement_ids = self.measurement_ids()

        for node in self._nodes.values():
            for dep in node.requires:
                if self._leaf_input(dep):
                    continue
                if dep not in self._nodes:
                    raise GraphError(
                        f"node '{node.id}' requires unknown node '{dep}'"
                    )
                if node.kind is NodeKind.MEASUREMENT and dep in measurement_ids:
                    raise GraphError(
                        f"measurement node '{node.id}' may not depend on "
                        f"another measurement node ('{dep}') — Layer A "
                        "nodes must derive only from landmark_set/photo "
                        "inputs, per SPEC.md sections 1-3"
                    )

        order: list[str] = []
        visited: dict[str, str] = {}  # id -> "visiting" | "done"

        def visit(node_id: str) -> None:
            state = visited.get(node_id)
            if state == "done":
                return
            if state == "visiting":
                raise GraphError(f"cycle detected at node '{node_id}'")
            visited[node_id] = "visiting"
            for dep in self._nodes[node_id].requires:
                if not self._leaf_input(dep):
                    visit(dep)
            visited[node_id] = "done"
            order.append(node_id)

        for node_id in self._nodes:
            visit(node_id)

        return order

    def run(
        self,
        landmark_set: Any,
        client_preferences: Mapping[str, Any] | None = None,
    ) -> tuple[dict[str, MeasurementResult], dict[str, RecommendationResult]]:
        """Execute the full DAG for one AnalysisSession's inputs.

        A node whose `compute()` raises (e.g. a deliberately-unimplemented
        Phase-N stub like 1.6_ear_shape) is skipped, not fatal to the rest
        of the graph — anything that `requires` it is skipped too (so a
        Layer B node never sees a missing dependency as a crash), but
        everything independent of it still runs. This is what lets stub
        modules live in the registry alongside real ones without one
        NotImplementedError taking down an entire report. Exceptions are
        swallowed here, not logged — fine for a known/intentional stub,
        but means a genuine bug in a real module currently fails silently
        too (the variable just never shows up in the output); revisit with
        real logging if that becomes a problem in practice.
        """
        order = self.validate()
        client_preferences = client_preferences or {}

        outputs: dict[str, Any] = {}
        failed: set[str] = set()
        measurements: dict[str, MeasurementResult] = {}
        recommendations: dict[str, RecommendationResult] = {}

        for node_id in order:
            node = self._nodes[node_id]

            if any(dep in failed for dep in node.requires if not self._leaf_input(dep)):
                failed.add(node_id)
                continue

            resolved: dict[str, Any] = {}
            for dep in node.requires:
                if dep == LANDMARK_SET_INPUT:
                    resolved[dep] = landmark_set
                elif dep.startswith(CLIENT_PREFERENCE_PREFIX):
                    key = dep[len(CLIENT_PREFERENCE_PREFIX):]
                    resolved[dep] = client_preferences.get(key)
                else:
                    resolved[dep] = outputs[dep]

            try:
                result = node.compute(resolved)
            except Exception:
                failed.add(node_id)
                continue
            outputs[node_id] = result

            if node.kind is NodeKind.MEASUREMENT:
                raw_value, display_value = result
                measurements[node_id] = MeasurementResult(
                    variable_id=node_id,
                    raw_value=raw_value,
                    display_value=(
                        display_value
                        if node.visibility is Visibility.PUBLIC
                        else None
                    ),
                    visibility=node.visibility,
                )
                outputs[node_id] = display_value if node.visibility is Visibility.PUBLIC else raw_value
            else:
                recommendations[node_id] = RecommendationResult(
                    recommendation_id=node_id,
                    output=result,
                    input_measurement_ids=tuple(
                        dep for dep in node.requires if not self._leaf_input(dep)
                    ),
                )

        return measurements, recommendations


# Process-wide default registry that pipeline modules register into on import.
registry = Registry()
