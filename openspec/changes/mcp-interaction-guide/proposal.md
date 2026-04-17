## Why

The MCP server is implemented and running, but there is no guide explaining how to interact with it locally. Developers evaluating or integrating the server need a precise, executable reference that covers the MCP protocol handshake, JSON-RPC message format, tool invocation, and local debugging — without relying on a graphical client.

## What Changes

- Add a comprehensive `docs/mcp-interaction-guide.md` covering the full local interaction lifecycle
- Document the mandatory MCP initialization handshake with all request/response pairs
- Demonstrate `tools/list`, `tools/call` for all three tools with example payloads and responses
- Explain stateful vs read-only tool behavior with before/after state examples
- Document the FastMCP `dev` inspector as an alternative interactive interface

## Capabilities

### New Capabilities
- `mcp-interaction-guide`: Step-by-step technical guide for running and interacting with the MCP server locally, covering initialization handshake, tool discovery, tool invocation, stateful behavior, error handling, and local debugging

### Modified Capabilities
<!-- No existing spec requirements are changing -->

## Impact

- New file: `docs/mcp-interaction-guide.md`
- No changes to server code, existing tests, or existing specs
- Supplements but does not replace `README.md`
