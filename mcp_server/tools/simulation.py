from __future__ import annotations

import time

from pydantic import BaseModel, Field

from mcp_server.state import _state


class RunSimulationInput(BaseModel):
    steps: int = Field(description="Number of simulation steps to advance", ge=1, le=100)
    input_value: float = Field(default=1.0, description="Scalar input fed into each step", ge=0.0)
    reset: bool = Field(default=False, description="If true, reset state to initial values before running")


def run_simulation(steps: int, input_value: float = 1.0, reset: bool = False) -> dict:
    """Execute a simulation sequence, advancing the shared state by the given number of steps."""
    if not (1 <= steps <= 100):
        return {"ok": False, "error": "steps must be between 1 and 100"}

    start = time.perf_counter()
    reset_applied = False

    if reset:
        _state.reset()
        reset_applied = True

    for _ in range(steps):
        _state.value = _state.value + input_value
        _state.history.append(_state.value)
        _state.step += 1

    duration_ms = (time.perf_counter() - start) * 1000

    return {
        "ok": True,
        "steps_executed": steps,
        "state": {
            "step": _state.step,
            "value": _state.value,
            "history": list(_state.history),
        },
        "metadata": {
            "duration_ms": round(duration_ms, 3),
            "reset_applied": reset_applied,
        },
    }
