import pytest

from mcp_server.state import SimulationState, _state


class TestSimulationStateInitialValues:
    def test_step_is_zero(self):
        s = SimulationState()
        assert s.step == 0

    def test_value_is_zero(self):
        s = SimulationState()
        assert s.value == 0.0

    def test_history_is_empty(self):
        s = SimulationState()
        assert s.history == []


class TestSimulationStateReset:
    def test_reset_clears_step(self):
        s = SimulationState(step=5, value=5.0, history=[1.0, 2.0, 3.0, 4.0, 5.0])
        s.reset()
        assert s.step == 0

    def test_reset_clears_value(self):
        s = SimulationState(step=3, value=3.0, history=[1.0, 2.0, 3.0])
        s.reset()
        assert s.value == 0.0

    def test_reset_clears_history(self):
        s = SimulationState(step=2, value=2.0, history=[1.0, 2.0])
        s.reset()
        assert s.history == []

    def test_reset_is_idempotent(self):
        s = SimulationState()
        s.reset()
        s.reset()
        assert s.step == 0
        assert s.value == 0.0
        assert s.history == []


class TestSingleton:
    def test_singleton_exists(self):
        assert _state is not None
        assert isinstance(_state, SimulationState)
