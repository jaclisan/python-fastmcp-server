## 1. Authoring

- [x] 1.1 Write the Project Overview section: what the server does, purpose, and one-line descriptions for all three tools
- [x] 1.2 Write the Architecture Overview section: MCP server model, in-memory state singleton, state lifecycle, technologies used
- [x] 1.3 Write the Prerequisites section: Python ≥ 3.11, pip, no external services required
- [x] 1.4 Write the Installation section: virtual environment creation (bash + PowerShell), activation commands, and `pip install -r requirements.txt`
- [x] 1.5 Write the Configuration section: `MCP_ALLOWED_ROOTS` and `MCP_MAX_FILE_SIZE_BYTES` env vars with defaults and descriptions in a table
- [x] 1.6 Write the Running the Server section: `fastmcp run mcp_server/server.py` and `python -m mcp_server` commands with expected behaviour
- [x] 1.7 Write the `run_simulation` tool subsection: description, input parameter table (steps, input_value, reset), success JSON schema, error JSON schema
- [x] 1.8 Write the `get_state` tool subsection: description, no required parameters, success JSON schema
- [x] 1.9 Write the `read_write_file` tool subsection: description, input parameter table (path, operation, content, encoding), read/write success schemas, error schema with all six error codes
- [x] 1.10 Write the Usage Examples section: `run_simulation` example showing before/after state, `get_state` example, `read_write_file` write-then-read round-trip example
- [x] 1.11 Write the Error Handling section: standard error envelope explanation, two example error response JSON blocks
- [x] 1.12 Write the Development and Testing section: `pytest tests/ -v` command, description of each test module, expected 41 passed / 1 skipped
- [x] 1.13 Write the Limitations and Notes section: in-memory state, filesystem sandbox, no auth layer

## 2. Verification

- [x] 2.1 Confirm all eleven spec requirements are met: each section exists and all required content is present
- [x] 2.2 Verify all JSON code blocks are valid (no syntax errors, no placeholder values like `<TBD>`)
- [x] 2.3 Verify shell command blocks are accurate against the actual project structure and `requirements.txt`
