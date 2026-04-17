import pytest

from mcp_server.state import SimulationState, _state
from mcp_server.tools.simulation import run_simulation


@pytest.fixture(autouse=True)
def reset_state():
    """Reset the shared singleton before each test."""
    _state.reset()
    yield
    _state.reset()


class TestRunSimulationNormalAdvance:
    def test_step_counter_increases(self):
        result = run_simulation(steps=3)
        assert result["ok"] is True
        assert result["state"]["step"] == 3

    def test_steps_executed_matches_input(self):
        result = run_simulation(steps=3)
        assert result["steps_executed"] == 3

    def test_history_grows_by_steps(self):
        run_simulation(steps=3)
        result = run_simulation(steps=2)
        assert len(result["state"]["history"]) == 5

    def test_default_input_value_increments_by_one(self):
        result = run_simulation(steps=1)
        assert result["state"]["value"] == pytest.approx(1.0)

    def test_response_has_ok_true(self):
        result = run_simulation(steps=1)
        assert result["ok"] is True

    def test_metadata_reset_applied_is_false_by_default(self):
        result = run_simulation(steps=1)
        assert result["metadata"]["reset_applied"] is False

    def test_metadata_duration_ms_is_non_negative(self):
        result = run_simulation(steps=1)
        assert result["metadata"]["duration_ms"] >= 0.0


class TestRunSimulationWithInputValue:
    def test_value_accumulates_correctly(self):
        result = run_simulation(steps=2, input_value=5.0)
        assert result["state"]["value"] == pytest.approx(10.0)

    def test_history_reflects_input_value(self):
        result = run_simulation(steps=3, input_value=2.0)
        assert result["state"]["history"] == pytest.approx([2.0, 4.0, 6.0])


class TestRunSimulationResetBeforeRun:
    def test_reset_clears_prior_state(self):
        run_simulation(steps=5)
        result = run_simulation(steps=1, reset=True)
        assert result["state"]["step"] == 1
        assert result["state"]["value"] == pytest.approx(1.0)
        assert len(result["state"]["history"]) == 1

    def test_reset_applied_flag_is_true(self):
        result = run_simulation(steps=1, reset=True)
        assert result["metadata"]["reset_applied"] is True


class TestRunSimulationInvalidSteps:
    def test_zero_steps_returns_error(self):
        result = run_simulation(steps=0)
        assert result["ok"] is False
        assert "steps must be between 1 and 100" in result["error"]

    def test_over_limit_steps_returns_error(self):
        result = run_simulation(steps=101)
        assert result["ok"] is False

    def test_invalid_steps_does_not_mutate_state(self):
        run_simulation(steps=3)
        run_simulation(steps=0)
        result = run_simulation(steps=0)
        assert _state.step == 3
