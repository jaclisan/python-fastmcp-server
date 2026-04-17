## ADDED Requirements

### Requirement: Server exposes a FastMCP application object at module level
The server module SHALL define a top-level `FastMCP` instance named `mcp`. This instance SHALL be the single registration point for all tools. The module SHALL be runnable via `fastmcp run <module_file>` and via `python -m <package>`.

#### Scenario: Server starts and lists tools
- **WHEN** a client sends a `tools/list` MCP request to the running server
- **THEN** the server SHALL respond with a JSON array containing exactly the three registered tools (`run_simulation`, `get_state`, `read_write_file`), each with a `name`, `description`, and `inputSchema`

#### Scenario: Direct module invocation
- **WHEN** the module is executed with `python -m mcp_server`
- **THEN** the server SHALL start and accept MCP connections on stdio transport without error

---

### Requirement: Server maintains a single shared SimulationState instance
The server SHALL maintain one `SimulationState` instance as a module-level singleton for the lifetime of the process. All tools that read or modify simulation state SHALL reference this same instance.

#### Scenario: State persists across successive tool calls within one session
- **WHEN** `run_simulation` is called and advances the simulation to step 3
- **THEN** a subsequent call to `get_state` SHALL return state reflecting step 3

#### Scenario: State resets on server restart
- **WHEN** the server process is stopped and restarted
- **THEN** the `SimulationState` SHALL be initialized to its default initial values

---

### Requirement: Server returns structured error envelopes for recoverable errors
For any tool invocation that encounters a recoverable error (invalid input, path violation, IO failure), the server SHALL return a JSON object with at minimum `"ok": false` and `"error"` string fields. The server SHALL NOT propagate raw Python tracebacks to the client for recoverable errors.

#### Scenario: Invalid tool input returns structured error
- **WHEN** a tool is called with a missing required field
- **THEN** the server SHALL return `{"ok": false, "error": "<description>"}` with an appropriate HTTP/MCP error status

#### Scenario: Unrecoverable internal error propagates via MCP error response
- **WHEN** an unexpected exception occurs inside a tool handler
- **THEN** FastMCP SHALL surface it as an MCP `error` response, and the server process SHALL remain running
