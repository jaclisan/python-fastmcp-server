## Context

The Model Context Protocol (MCP) is an open standard for exposing callable tools to AI clients and CLI orchestrators. FastMCP is a lightweight Python framework that wraps the MCP wire protocol behind a decorator-based API, removing boilerplate from tool registration and request dispatch.

This design covers a single-process, locally-executable Python server that:
- Registers three functional tools via FastMCP
- Maintains a shared in-memory simulation state across tool invocations within a single server process
- Runs without any external services, databases, or network dependencies

The server has no pre-existing codebase to migrate from; this is a greenfield implementation.

## Goals / Non-Goals

**Goals:**
- Define the module structure, entry-point wiring, and FastMCP app composition
- Specify how shared mutable state is stored and accessed safely within a single-threaded Python process
- Identify key technical decisions for tool schema validation, error handling, and file path sandboxing
- Serve as the implementation contract for the three tool specifications

**Non-Goals:**
- Multi-process or distributed state sharing
- Persistent state across server restarts (no file- or DB-backed persistence)
- Authentication, authorization, or TLS termination
- Publishing to PyPI or packaging as a standalone binary
- Streaming or long-running async tool responses

## Decisions

### D1 — Single shared state object, module-level singleton

**Decision**: The simulation state is stored in a module-level `SimulationState` dataclass instance. All three tools import and mutate (or read) this singleton directly.

**Rationale**: FastMCP runs tool handlers in the same process and, by default, in a single-threaded event loop. A module-level singleton is the simplest correct approach — no lock contention, no dependency injection complexity.

**Alternatives considered**:
- *Contextvar / request-scoped state*: Unnecessary; MCP tools are stateless HTTP-style calls, not concurrent coroutines sharing state.
- *External store (Redis, SQLite)*: Adds infrastructure requirements incompatible with the "local, zero-dependencies" goal.

---

### D2 — Input validation via Pydantic models, not raw dicts

**Decision**: Each tool's input is typed with a Pydantic `BaseModel`. FastMCP automatically deserializes and validates tool call arguments against the model before invoking the handler.

**Rationale**: Pydantic is already a FastMCP dependency. Using typed models gives free validation, clear schema generation for the MCP `tools/list` endpoint, and IDE support for tool authors.

**Alternatives considered**:
- *Manual JSON Schema dicts*: More verbose, error-prone, no automatic coercion.
- *TypedDict*: No runtime validation.

---

### D3 — File path sandboxing via allowlist prefix check

**Decision**: The filesystem tool resolves the requested path to an absolute path and checks it against a configurable `ALLOWED_ROOTS` list (default: `["./data"]`). Any path that does not start with an allowed root prefix is rejected with a structured error before any I/O occurs.

**Rationale**: Prevents path traversal attacks (e.g., `../../etc/passwd`). Using `os.path.realpath` before the prefix check handles symlinks and `..` components.

**Alternatives considered**:
- *Chroot / OS-level sandboxing*: Overkill for a local dev tool; adds platform complexity.
- *Regex allowlist on raw input string*: Bypassable via `../` sequences; rejected.

---

### D4 — Structured error responses, not Python exceptions propagated raw

**Decision**: Tool handlers catch expected errors (invalid input, IO failure, path violation) and return a structured `ErrorResponse` dict rather than raising. Unexpected errors are allowed to propagate and are surfaced by FastMCP as MCP `error` responses.

**Rationale**: Gives clients a consistent, parseable error envelope. MCP clients that receive a raw Python traceback have no reliable way to distinguish error categories.

---

### D5 — Server entry point via `fastmcp run` / `python -m`

**Decision**: The server is runnable both via `fastmcp run server.py` (FastMCP CLI) and `python -m mcp_server` (direct module invocation). The `FastMCP` app object is exposed at module level as `mcp`.

**Rationale**: The FastMCP CLI handles stdio/SSE transport selection automatically. Exposing the app object at module level keeps the `__main__` block minimal and testable.

## Risks / Trade-offs

| Risk | Mitigation |
|---|---|
| In-memory state lost on restart | Documented as an explicit non-goal; clients are expected to re-initialize. |
| Single-threaded model breaks if FastMCP adds async concurrency | Use `asyncio.Lock` around state mutations if async tool handlers are introduced in future. |
| Allowlist misconfiguration exposes unintended paths | Default allowlist is restricted to `./data`; override requires explicit environment variable. |
| Pydantic v1 vs v2 API differences | Pin `pydantic>=2.0` in requirements; use v2 model syntax throughout. |
| Large file reads exceed memory | Filesystem tool enforces a configurable `MAX_FILE_SIZE_BYTES` limit (default: 1 MB). |
