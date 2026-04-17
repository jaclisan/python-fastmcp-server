## ADDED Requirements

### Requirement: Guide documents project prerequisites and setup
The guide SHALL list all prerequisites (Python ≥ 3.11, FastMCP ≥ 2.0, no external services) and SHALL provide step-by-step commands to create a virtual environment, activate it, and install dependencies via `pip install -r requirements.txt`.

#### Scenario: Developer can complete setup from a fresh clone
- **WHEN** a developer follows the Prerequisites and Setup sections in order
- **THEN** they SHALL have a working venv with all dependencies installed and be ready to start the server

---

### Requirement: Guide documents how to start the server
The guide SHALL show the command `fastmcp run mcp_server/server.py` and explain that: the server runs over stdio transport, produces no banner or log output, and blocks waiting for newline-delimited JSON-RPC 2.0 messages.

#### Scenario: Developer understands why the server appears to hang
- **WHEN** a developer reads the Starting the Server section
- **THEN** they SHALL understand that blocking on stdin is expected behavior, not an error

---

### Requirement: Guide documents the MCP initialization handshake
The guide SHALL document that MCP REQUIRES a three-step initialization handshake before any tool calls are valid. It SHALL show the complete `initialize` request, the `initialize` response, and the `notifications/initialized` notification — each as a fenced JSON code block — and SHALL state that sending tool calls before this handshake completes results in an error.

#### Scenario: Developer knows the full handshake message sequence
- **WHEN** a developer reads the Initialization Handshake section
- **THEN** they SHALL see all three message exchanges (initialize request, initialize response, initialized notification) with complete JSON payloads

#### Scenario: Developer understands the consequence of skipping the handshake
- **WHEN** a developer reads the Initialization Handshake section
- **THEN** they SHALL see an explanation stating that `tools/list` and `tools/call` requests sent before initialization return an error

---

### Requirement: Guide documents tools/list request and response
The guide SHALL show the complete JSON-RPC `tools/list` request and the expected response listing all three tools (`run_simulation`, `get_state`, `read_write_file`) with their descriptions and input schemas.

#### Scenario: Developer can identify all tools from the guide
- **WHEN** a developer reads the Tool Discovery section
- **THEN** they SHALL see the exact `tools/list` request payload and the full response with all three tool entries

---

### Requirement: Guide documents tools/call for run_simulation with stateful example
The guide SHALL show a `tools/call` request for `run_simulation` and the response, and SHALL include a before/after example demonstrating that `step`, `value`, and `history` change after the call. It SHALL note that calling `run_simulation` with `reset: true` resets state before running.

#### Scenario: Developer understands state progression after run_simulation
- **WHEN** a developer reads the run_simulation invocation example
- **THEN** they SHALL see the initial state, the call payload, and the resulting state with updated `step`, `value`, and `history`

#### Scenario: Developer understands the reset parameter
- **WHEN** a developer reads the run_simulation section
- **THEN** they SHALL see an example or explanation showing that `reset: true` clears state before executing steps

---

### Requirement: Guide documents tools/call for get_state
The guide SHALL show a `tools/call` request for `get_state` (no parameters required) and the expected response, and SHALL note that `get_state` is read-only and does not modify server state.

#### Scenario: Developer knows get_state requires no parameters
- **WHEN** a developer reads the get_state invocation example
- **THEN** they SHALL see that `arguments: {}` is a valid call and that no input is required

---

### Requirement: Guide documents tools/call for read_write_file
The guide SHALL show a complete write call followed by a read call on the same path, demonstrating the round-trip. It SHALL document the `path`, `operation`, `content`, and `encoding` parameters. It SHALL show at least one error response (e.g., `PATH_VIOLATION`) and explain the sandboxing constraint (`MCP_ALLOWED_ROOTS`).

#### Scenario: Developer understands the write-then-read round-trip
- **WHEN** a developer reads the read_write_file section
- **THEN** they SHALL see a write request, its success response, a read request, and the response returning the written content

#### Scenario: Developer understands the path sandboxing constraint
- **WHEN** a developer reads the read_write_file section
- **THEN** they SHALL see an error example for a path outside `ALLOWED_ROOTS` and understand that `MCP_ALLOWED_ROOTS` controls the sandbox boundary

---

### Requirement: Guide documents error response structure
The guide SHALL document the standard error envelope (`ok: false`, `error` message, optional `error_code`) and show at least two example error JSON blocks from different tools or scenarios.

#### Scenario: Developer recognizes an error response
- **WHEN** a developer reads the Error Handling section
- **THEN** they SHALL see a JSON block containing `ok: false`, `error`, and `error_code` fields

---

### Requirement: Guide documents the FastMCP dev inspector as a GUI alternative
The guide SHALL document `fastmcp dev mcp_server/server.py` as a browser-based alternative to raw stdio interaction, and SHALL explain that it opens the MCP Inspector UI where tools can be called interactively without managing the handshake manually.

#### Scenario: Developer knows how to launch the inspector
- **WHEN** a developer reads the Local Debugging section
- **THEN** they SHALL see the exact `fastmcp dev` command and understand it opens a browser UI

---

### Requirement: Guide documents the python -m mcp_server alternative start command
The guide SHALL document `python -m mcp_server` as an alternative to `fastmcp run mcp_server/server.py` and SHALL note that both commands produce the same stdio-transport behavior.

#### Scenario: Developer has two equivalent start commands
- **WHEN** a developer reads the Starting the Server section
- **THEN** they SHALL see both `fastmcp run mcp_server/server.py` and `python -m mcp_server` listed as valid start commands
