## Why

Python developers need a local, self-contained MCP server they can run without external infrastructure. FastMCP provides a minimal framework for exposing tools over the Model Context Protocol, but no reference implementation exists that demonstrates stateful tools, safe read-only queries, and constrained file I/O in a single server — leaving teams to rediscover the same patterns from scratch.

## What Changes

- Introduce a new local-executable Python MCP server implemented with FastMCP
- Define three MCP tools: a stateful simulation execution tool, a read-only state query tool, and a constrained file system tool
- Establish the internal state model, its lifecycle, and the rules governing shared state access across tools
- Specify client invocation patterns (CLI and Python script) with example requests and responses

## Capabilities

### New Capabilities

- `mcp-server-core`: Top-level server bootstrap — entry point, FastMCP app wiring, and runtime lifecycle
- `simulation-tool`: Stateful simulation execution tool that advances an internal simulation state across successive invocations
- `state-query-tool`: Read-only tool that returns the current simulation state without modifying it
- `filesystem-tool`: File read/write tool with path allowlist enforcement, validation, and structured error handling

### Modified Capabilities

<!-- No existing capabilities are affected by this change -->

## Impact

- **New dependency**: `fastmcp` (Python package)
- **Runtime environment**: Local Python 3.11+ process; no network services required
- **State persistence**: In-memory only — state resets on server restart; no database or file-backed persistence
- **Affected APIs**: None — this is a net-new server with no existing consumers
- **Security boundary**: File system tool is restricted to a configurable path allowlist; no arbitrary FS access
