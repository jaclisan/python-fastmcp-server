## ADDED Requirements

### Requirement: Tool is registered as `run_simulation`
The simulation execution tool SHALL be registered with the name `run_simulation`. Its MCP `inputSchema` SHALL be derived from the following Pydantic model fields:

| Field | Type | Required | Constraints | Description |
|---|---|---|---|---|
| `steps` | `integer` | yes | `>= 1`, `<= 100` | Number of simulation steps to advance |
| `input_value` | `number` | no | `>= 0.0` | Optional scalar input fed into each step |
| `reset` | `boolean` | no | default `false` | If `true`, reset state to initial values before running |

The tool SHALL return a JSON object conforming to the success response schema:

```json
{
  "ok": true,
  "steps_executed": <integer>,
  "state": {
    "step": <integer>,
    "value": <number>,
    "history": [<number>, ...]
  },
  "metadata": {
    "duration_ms": <number>,
    "reset_applied": <boolean>
  }
}
```

#### Scenario: Normal step advancement
- **WHEN** `run_simulation` is called with `{"steps": 3}`
- **THEN** the simulation state `step` counter SHALL increase by 3, `history` SHALL contain 3 new entries, and the response SHALL include `"ok": true` and `"steps_executed": 3`

#### Scenario: Step advancement with input value
- **WHEN** `run_simulation` is called with `{"steps": 2, "input_value": 5.0}`
- **THEN** each simulated step SHALL incorporate `5.0` as the input scalar, and the resulting `value` in the state SHALL reflect the computation

#### Scenario: Reset before run
- **WHEN** `run_simulation` is called with `{"steps": 1, "reset": true}`
- **THEN** the state SHALL be reset to its initial values first, then 1 step SHALL be executed, and the response `metadata.reset_applied` SHALL be `true`

#### Scenario: Steps out of range
- **WHEN** `run_simulation` is called with `{"steps": 0}` or `{"steps": 101}`
- **THEN** the server SHALL return `{"ok": false, "error": "steps must be between 1 and 100"}` without modifying the simulation state

---

### Requirement: Simulation state model is well-defined
The `SimulationState` SHALL be a Pydantic dataclass or `BaseModel` with the following fields:

| Field | Type | Initial value | Description |
|---|---|---|---|
| `step` | `integer` | `0` | Total steps executed since last reset |
| `value` | `float` | `0.0` | Running computed value after last step |
| `history` | `list[float]` | `[]` | Ordered list of `value` snapshots after each step |

The computation for each step SHALL be: `new_value = current_value + input_value` (where `input_value` defaults to `1.0` if not provided).

#### Scenario: Initial state values
- **WHEN** the server starts (or after a reset)
- **THEN** `SimulationState.step` SHALL be `0`, `SimulationState.value` SHALL be `0.0`, and `SimulationState.history` SHALL be an empty list

#### Scenario: History grows with each step
- **WHEN** `run_simulation` is called N times with `steps=1` each time
- **THEN** `history` SHALL contain exactly N entries
