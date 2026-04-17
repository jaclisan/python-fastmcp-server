## 1. Project Setup

- [x] 1.1 Create the package directory structure: `mcp_server/` with `__init__.py`, `__main__.py`, `server.py`, `state.py`, `tools/` subpackage
- [x] 1.2 Add `requirements.txt` (or `pyproject.toml`) with `fastmcp>=2.0` and `pydantic>=2.0` dependencies
- [x] 1.3 Add `data/` directory (default allowed root) with a `.gitkeep` file

## 2. State Model

- [x] 2.1 Implement `SimulationState` as a Pydantic `BaseModel` in `state.py` with fields `step: int = 0`, `value: float = 0.0`, `history: list[float] = []`
- [x] 2.2 Add a `reset()` method on `SimulationState` that restores all fields to their initial values
- [x] 2.3 Instantiate the module-level singleton `_state = SimulationState()` in `state.py`
- [x] 2.4 Write unit tests verifying initial values and `reset()` behaviour

## 3. Server Core

- [x] 3.1 Create `server.py` that instantiates `mcp = FastMCP("python-fastmcp-server")` at module level
- [x] 3.2 Wire `__main__.py` to call `mcp.run()` so `python -m mcp_server` starts the server
- [x] 3.3 Verify `fastmcp run mcp_server/server.py` starts without error and `tools/list` returns an empty array (pre-tool registration)

## 4. `run_simulation` Tool

- [x] 4.1 Define `RunSimulationInput` Pydantic model with `steps: int` (1–100), `input_value: float = 1.0` (>= 0.0), `reset: bool = False`
- [x] 4.2 Implement `run_simulation` handler: optionally reset state, run `steps` iterations computing `new_value = current_value + input_value`, append each value to `history`, increment `step`
- [x] 4.3 Register the handler with `@mcp.tool()` in `server.py`
- [x] 4.4 Return success response with `ok`, `steps_executed`, `state` snapshot, and `metadata` (including `duration_ms` and `reset_applied`)
- [x] 4.5 Return `{"ok": false, "error": "..."}` for out-of-range `steps` without mutating state
- [x] 4.6 Write unit tests covering: normal advance, advance with `input_value`, reset-before-run, and invalid `steps` values

## 5. `get_state` Tool

- [x] 5.1 Implement `get_state` handler that reads the `_state` singleton and returns `{"ok": true, "state": {...}}` with no input parameters
- [x] 5.2 Register the handler with `@mcp.tool()` in `server.py`
- [x] 5.3 Write unit tests verifying: initial response, response after `run_simulation`, and idempotency across repeated calls

## 6. `read_write_file` Tool

- [x] 6.1 Implement `ALLOWED_ROOTS` configuration: read `MCP_ALLOWED_ROOTS` env var (colon-separated), default to `["./data"]`; resolve each root to an absolute path at startup
- [x] 6.2 Implement `MAX_FILE_SIZE_BYTES` configuration: read `MCP_MAX_FILE_SIZE_BYTES` env var, default to `1_048_576`
- [x] 6.3 Implement path validation function: call `os.path.realpath(path)`, check the result starts with at least one allowed root; return `PATH_VIOLATION` error if not
- [x] 6.4 Define `ReadWriteFileInput` Pydantic model with `path: str`, `operation: Literal["read", "write"]`, `content: str | None = None`, `encoding: str = "utf-8"`
- [x] 6.5 Implement `read` branch: validate path, stat file size against `MAX_FILE_SIZE_BYTES`, read and return content with `size_bytes`
- [x] 6.6 Implement `write` branch: validate `content` is present, validate path, create intermediate directories via `Path.mkdir(parents=True)`, write content, return `size_bytes`
- [x] 6.7 Map `FileNotFoundError` → `FILE_NOT_FOUND`, `PermissionError` → `PERMISSION_DENIED`, size breach → `SIZE_EXCEEDED`, path check failure → `PATH_VIOLATION`, missing content → `INVALID_INPUT`
- [x] 6.8 Register the handler with `@mcp.tool()` in `server.py`
- [x] 6.9 Write unit tests covering: successful read, successful write with directory creation, path traversal rejection, symlink-outside-root rejection, size limit enforcement, and file-not-found handling

## 7. Integration & Validation

- [x] 7.1 Run `fastmcp run mcp_server/server.py` and call `tools/list`; verify all three tools appear with correct names and schemas
- [x] 7.2 Invoke `run_simulation` via the MCP client, then `get_state`; verify state consistency
- [x] 7.3 Invoke `read_write_file` with a write then a read on the same path; verify round-trip content fidelity
- [x] 7.4 Attempt a path traversal via `read_write_file`; verify `PATH_VIOLATION` error is returned
- [x] 7.5 Confirm server process remains running after each error-case invocation
