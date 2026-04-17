## Context

The MCP server (`python-fastmcp-server`) is fully implemented with three tools (`run_simulation`, `get_state`, `read_write_file`) and a passing test suite (41 passed, 1 skipped). The server speaks MCP 2024-11-05 over stdio transport. No interactive guide exists — developers attempting to interact with it directly encounter the initialization handshake requirement and JSON-RPC message format, which are non-obvious without documentation.

## Goals / Non-Goals

**Goals:**
- Produce `docs/mcp-interaction-guide.md`: a single self-contained technical guide
- Cover the complete local interaction lifecycle from server start to tool call
- Document the MCP initialization handshake explicitly with all message pairs
- Show `tools/list` and `tools/call` for all three tools with real request/response examples
- Document stateful behavior (before/after state for `run_simulation`)
- Document error responses and the `ok: false` envelope
- Show the FastMCP dev inspector (`fastmcp dev`) as the GUI alternative

**Non-Goals:**
- Changes to server source code or tests
- Documentation of remote/SSE/HTTP transport modes
- Claude Desktop configuration instructions
- Coverage of MCP features not used by this server (resources, prompts)

## Decisions

### Single markdown file under `docs/`
A standalone `docs/mcp-interaction-guide.md` rather than embedding into `README.md`. Rationale: the guide is long, protocol-heavy, and targets a different audience (integrators and protocol evaluators) than the setup-focused README. Keeps both documents focused.

### Document raw stdio JSON-RPC AND the FastMCP dev inspector
Both approaches are shown. Raw stdio is documented first (authoritative) because it exposes the protocol directly; `fastmcp dev` is shown as a practical shortcut. This ensures the guide is useful even without Node.js installed.

### All three tools demonstrated with real payloads
Rather than abstractly describing input schemas, the guide shows exact JSON requests and the exact JSON responses the server returns, including the state-progression example for `run_simulation`.

## Risks / Trade-offs

- [Drift risk] Guide examples may become stale if tool schemas change → Mitigation: note in the guide that schema ground truth is `openspec/specs/`
- [Platform specificity] PowerShell pipe examples differ from bash → Mitigation: show both variants where they differ

## Open Questions

None — scope is fully bounded.
