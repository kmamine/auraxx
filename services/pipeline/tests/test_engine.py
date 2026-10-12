import pytest

from services.pipeline.engine import GraphError, NodeKind, Registry, Visibility


def test_topological_order_and_traceability():
    reg = Registry()

    @reg.register(
        id="m1", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.PUBLIC
    )
    def m1(inputs):
        return (0.42, "tall")

    @reg.register(
        id="m2", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.INTERNAL_ONLY
    )
    def m2(inputs):
        return (0.05, "low")

    @reg.register(id="r1", kind=NodeKind.RECOMMENDATION, requires=("m1", "m2"))
    def r1(inputs):
        return f"{inputs['m1']}/{inputs['m2']}"

    measurements, recommendations = reg.run(landmark_set=object())

    assert measurements["m1"].display_value == "tall"
    assert measurements["m2"].display_value is None  # internal-only never surfaces a display_value
    assert measurements["m2"].raw_value == 0.05
    assert recommendations["r1"].input_measurement_ids == ("m1", "m2")
    assert recommendations["r1"].output == "tall/0.05"


def test_measurement_cannot_depend_on_measurement():
    reg = Registry()

    @reg.register(
        id="m1", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.PUBLIC
    )
    def m1(inputs):
        return (1, 1)

    @reg.register(id="m2", kind=NodeKind.MEASUREMENT, requires=("m1",), visibility=Visibility.PUBLIC)
    def m2(inputs):
        return (1, 1)

    with pytest.raises(GraphError):
        reg.validate()


def test_unknown_dependency_raises():
    reg = Registry()

    @reg.register(id="r1", kind=NodeKind.RECOMMENDATION, requires=("does_not_exist",))
    def r1(inputs):
        return None

    with pytest.raises(GraphError):
        reg.validate()


def test_run_skips_node_that_raises_without_crashing():
    """A node whose compute() raises (e.g. an intentionally-unimplemented
    stub like 1.6_ear_shape) must not take down the rest of the graph —
    this is the fix for the bug where registering ear_shape into the live
    registry would have crashed every report at run() time."""
    reg = Registry()

    @reg.register(id="m1", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.PUBLIC)
    def m1(inputs):
        return (1, "ok")

    @reg.register(id="m_stub", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.PUBLIC)
    def m_stub(inputs):
        raise NotImplementedError("not built yet")

    @reg.register(id="r_unaffected", kind=NodeKind.RECOMMENDATION, requires=("m1",))
    def r_unaffected(inputs):
        return f"based on {inputs['m1']}"

    measurements, recommendations = reg.run(landmark_set=object())

    assert measurements["m1"].display_value == "ok"
    assert "m_stub" not in measurements
    assert recommendations["r_unaffected"].output == "based on ok"


def test_run_skips_recommendation_depending_on_failed_measurement():
    """A recommendation that requires a failed measurement must be skipped
    too, rather than crashing on a KeyError when it tries to read the
    missing dependency out of outputs."""
    reg = Registry()

    @reg.register(id="m_stub", kind=NodeKind.MEASUREMENT, requires=("landmark_set",), visibility=Visibility.PUBLIC)
    def m_stub(inputs):
        raise NotImplementedError("not built yet")

    @reg.register(id="r_depends_on_stub", kind=NodeKind.RECOMMENDATION, requires=("m_stub",))
    def r_depends_on_stub(inputs):
        return inputs["m_stub"]  # would KeyError if ever reached

    measurements, recommendations = reg.run(landmark_set=object())

    assert "m_stub" not in measurements
    assert "r_depends_on_stub" not in recommendations


def test_full_spec_graph_registers_and_validates():
    """The real Phase-0/1 SPEC module stubs (not called, just registered) must
    form a valid DAG even though their compute() bodies raise
    NotImplementedError — proves the topology is sound before any CV work
    exists."""
    from services.pipeline import measurements, recommendations  # noqa: F401
    from services.pipeline.engine import registry as default_registry

    order = default_registry.validate()
    assert "1.1_face_shape" in order
    assert "4.1_beard_shape" in order
    assert order.index("1.1_face_shape") < order.index("4.1_beard_shape")
