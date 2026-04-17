## ADDED Requirements

### Requirement: Tool is registered as `get_state`
The state query tool SHALL be registered with the name `get_state`. It SHALL accept no input parameters (empty `inputSchema`). It SHALL return the current `SimulationState` as a JSON object without modifying any server-side state.

The tool SHALL return a JSON object conforming to the following schema:

```json
{
  "ok": true,
  "state": {
    "step": <integer>,
    "value": <number>,
    "history": [<number>, ...]
  }
}
```

#### Scenario: Query on fresh server
- **WHEN** `get_state` is called immediately after server start with no prior `run_simulation` calls
- **THEN** the response SHALL be `{"ok": true, "state": {"step": 0, "value": 0.0, "history": []}}`

#### Scenario: Query reflects latest simulation state
- **WHEN** `run_simulation` has been called and advanced state to step 5 with value 5.0
- **THEN** `get_state` SHALL return `{"ok": true, "state": {"step": 5, "value": 5.0, "history": [1.0, 2.0, 3.0, 4.0, 5.0]}}`

#### Scenario: Repeated calls are idempotent
- **WHEN** `get_state` is called N times consecutively without any intervening `run_simulation` calls
- **THEN** every response SHALL be identical and no state mutation SHALL occur

---

### Requirement: `get_state` is safe to call concurrently
If the server runtime issues concurrent tool calls (e.g., future async support), `get_state` SHALL return a consistent snapshot without partial reads.

#### Scenario: Read during concurrent write (future-safe)
- **WHEN** `get_state` is called while `run_simulation` is executing
- **THEN** `get_state` SHALL return either the state before or after the concurrent mutation — never a partially-written intermediate state
