import pytest

from mcp_server.state import _state
from mcp_server.tools.simulation import run_simulation
from mcp_server.tools.state_query import get_state


@pytest.fixture(autouse=True)
def reset_state():
    _state.reset()
    yield
    _state.reset()


class TestGetStateInitial:
    def test_ok_is_true(self):
        result = get_state()
        assert result["ok"] is True

    def test_initial_step_is_zero(self):
        result = get_state()
        assert result["state"]["step"] == 0

    def test_initial_value_is_zero(self):
        result = get_state()
        assert result["state"]["value"] == 0.0

    def test_initial_history_is_empty(self):
        result = get_state()
        assert result["state"]["history"] == []


class TestGetStateAfterSimulation:
    def test_reflects_latest_simulation_state(self):
        run_simulation(steps=5)
        result = get_state()
        assert result["state"]["step"] == 5
        assert result["state"]["value"] == pytest.approx(5.0)
        assert len(result["state"]["history"]) == 5

    def test_history_values_are_correct(self):
        run_simulation(steps=3, input_value=2.0)
        result = get_state()
        assert result["state"]["history"] == pytest.approx([2.0, 4.0, 6.0])


class TestGetStateIdempotency:
    def test_repeated_calls_return_same_result(self):
        run_simulation(steps=2)
        r1 = get_state()
        r2 = get_state()
        r3 = get_state()
        assert r1 == r2 == r3

    def test_does_not_mutate_state(self):
        run_simulation(steps=3)
        before = _state.step
        get_state()
        get_state()
        assert _state.step == before
