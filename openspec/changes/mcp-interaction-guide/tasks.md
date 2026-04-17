## 1. Document Structure and Setup Section

- [x] 1.1 Create `docs/` directory and `docs/mcp-interaction-guide.md` file
- [x] 1.2 Write the document header, scope statement, and table of contents
- [x] 1.3 Write the Prerequisites section (Python ≥ 3.11, FastMCP ≥ 2.0, no external services)
- [x] 1.4 Write the Setup section with venv creation, activation (bash + PowerShell), and `pip install -r requirements.txt`
- [x] 1.5 Write the directory structure overview

## 2. Starting the Server

- [x] 2.1 Write the Starting the Server section with `fastmcp run mcp_server/server.py`
- [x] 2.2 Document `python -m mcp_server` as the alternative start command
- [x] 2.3 Explain stdio transport, blocking behavior, and no-banner behavior

## 3. MCP Initialization Handshake

- [x] 3.1 Write the Initialization Handshake section intro explaining why it is required
- [x] 3.2 Document Step 1: `initialize` request with complete JSON payload
- [x] 3.3 Document Step 1: `initialize` response with complete JSON payload (including `serverInfo`, `capabilities`, `protocolVersion`)
- [x] 3.4 Document Step 2: `notifications/initialized` notification (no response)
- [x] 3.5 Add a note explaining the error returned when tool calls are sent before initialization

## 4. Tool Discovery

- [x] 4.1 Write the Tool Discovery section with the complete `tools/list` request JSON
- [x] 4.2 Show the full `tools/list` response listing all three tools with descriptions and schemas
- [x] 4.3 Explain the input schema format (properties, types, constraints)

## 5. Tool Invocation — run_simulation

- [x] 5.1 Write the `run_simulation` section with a basic `tools/call` request and response
- [x] 5.2 Add a before/after state example showing `step`, `value`, and `history` progression
- [x] 5.3 Document the `reset: true` parameter with a separate example or note
- [x] 5.4 Document input constraints (`steps` 1–100, `input_value` ≥ 0.0)

## 6. Tool Invocation — get_state

- [x] 6.1 Write the `get_state` section showing a `tools/call` request with `arguments: {}`
- [x] 6.2 Show the expected response with the current state object
- [x] 6.3 Note that `get_state` is read-only and does not modify server state

## 7. Tool Invocation — read_write_file

- [x] 7.1 Write the `read_write_file` section documenting all four parameters (`path`, `operation`, `content`, `encoding`)
- [x] 7.2 Show a complete write call request and success response
- [x] 7.3 Show a complete read call on the same path and the response returning written content
- [x] 7.4 Show a `PATH_VIOLATION` error response example for a path outside `ALLOWED_ROOTS`
- [x] 7.5 Explain the `MCP_ALLOWED_ROOTS` sandbox and the default `./data` boundary

## 8. Error Handling

- [x] 8.1 Write the Error Handling section documenting the `ok: false` envelope
- [x] 8.2 Show at least two error JSON examples from different tools/scenarios
- [x] 8.3 List all six `read_write_file` error codes with one-line descriptions

## 9. Local Debugging

- [x] 9.1 Write the Local Debugging section documenting `fastmcp dev mcp_server/server.py`
- [x] 9.2 Explain that the inspector opens a browser UI and manages the handshake automatically
- [x] 9.3 Note Node.js requirement (if any) for `fastmcp dev`

## 10. Verification

- [x] 10.1 Verify all 10 spec requirements are addressed by corresponding guide sections
- [x] 10.2 Verify all JSON payloads in the guide are valid (parse each block)
- [x] 10.3 Verify the write-then-read example produces a consistent round-trip
- [x] 10.4 Verify the state-progression example values are arithmetically correct
