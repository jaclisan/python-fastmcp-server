from __future__ import annotations

from pydantic import BaseModel, Field


class SimulationState(BaseModel):
    step: int = Field(default=0, description="Total steps executed since last reset")
    value: float = Field(default=0.0, description="Running computed value after last step")
    history: list[float] = Field(default_factory=list, description="Ordered value snapshots after each step")

    def reset(self) -> None:
        """Restore all fields to their initial values."""
        self.step = 0
        self.value = 0.0
        self.history = []


# Module-level singleton — shared across all tool invocations within one process.
_state = SimulationState()
