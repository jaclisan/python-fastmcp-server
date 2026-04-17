## ADDED Requirements

### Requirement: README contains a Project Overview section
The README SHALL open with a "Project Overview" section that states what the server does, its purpose, and lists all three exposed tools (`run_simulation`, `get_state`, `read_write_file`) with a one-line description of each.

#### Scenario: Reader can identify all tools from the overview
- **WHEN** a developer reads only the Project Overview section
- **THEN** they SHALL be able to name all three tools and understand what each one does at a high level

---

### Requirement: README contains an Architecture Overview section
The README SHALL include an "Architecture Overview" section that explains the MCP server model (single process, stdio transport), describes in-memory singleton state (`SimulationState`), and lists technologies used (Python 3.11+, FastMCP, Pydantic v2).

#### Scenario: Reader understands state lifecycle
- **WHEN** a developer reads the Architecture Overview section
- **THEN** they SHALL understand that state is in-memory only and resets on server restart

---

### Requirement: README contains a Prerequisites section
The README SHALL list Python ≥ 3.11 and pip as required. It SHALL note that no external services are needed.

#### Scenario: Developer knows exact Python version requirement
- **WHEN** a developer reads the Prerequisites section
- **THEN** they SHALL see that Python 3.11 or newer is required

---

### Requirement: README contains an Installation section
The README SHALL provide step-by-step shell commands for: cloning or entering the project directory, creating a virtual environment, activating it (both bash and PowerShell variants), and running `pip install -r requirements.txt`.

#### Scenario: Developer can follow installation without prior context
- **WHEN** a developer follows the Installation section commands in order
- **THEN** all dependencies SHALL be installed with no additional steps required

---

### Requirement: README contains a Configuration section
The README SHALL document the two environment variables: `MCP_ALLOWED_ROOTS` (colon-separated list of allowed file paths, default `./data`) and `MCP_MAX_FILE_SIZE_BYTES` (integer byte limit for reads, default `1048576`). It SHALL include a table with variable name, default value, and description.

#### Scenario: Developer can identify all configurable knobs
- **WHEN** a developer reads the Configuration section
- **THEN** they SHALL see both environment variables with their defaults and purpose

---

### Requirement: README contains a Running the Server section
The README SHALL show both supported start commands: `fastmcp run mcp_server/server.py` and `python -m mcp_server`. It SHALL describe that the server listens on stdio transport and accepts MCP `tools/list` requests.

#### Scenario: Developer knows how to start the server
- **WHEN** a developer reads the Running the Server section
- **THEN** they SHALL have at least two concrete commands they can run immediately

---

### Requirement: README documents all three tools with full schemas
The README SHALL contain a dedicated subsection for each tool under a "Exposed Tools" heading. Each subsection SHALL include: tool name, description, a table of input parameters (name, type, required, default, constraints, description), and the success and error response JSON schemas presented in fenced code blocks.

#### Scenario: `run_simulation` input table is complete
- **WHEN** a developer reads the `run_simulation` subsection
- **THEN** they SHALL see all three parameters (`steps`, `input_value`, `reset`) with their types, defaults, and constraints

#### Scenario: `get_state` documents no required parameters
- **WHEN** a developer reads the `get_state` subsection
- **THEN** they SHALL understand that no input parameters are needed

#### Scenario: `read_write_file` documents error codes
- **WHEN** a developer reads the `read_write_file` subsection
- **THEN** they SHALL see all six error codes (`PATH_VIOLATION`, `FILE_NOT_FOUND`, `PERMISSION_DENIED`, `SIZE_EXCEEDED`, `INVALID_INPUT`, `IO_ERROR`)

---

### Requirement: README contains a Usage Examples section
The README SHALL include a "Usage Examples" section with at least one concrete example per tool. Each example SHALL show: the Python `fastmcp` client call or equivalent JSON payload, the expected JSON response, and a brief explanation of the state change or result.

#### Scenario: Simulation example shows state progression
- **WHEN** a developer reads the `run_simulation` example
- **THEN** they SHALL see a before/after showing how `step` and `history` change

#### Scenario: File write-then-read example demonstrates round-trip
- **WHEN** a developer reads the `read_write_file` example
- **THEN** they SHALL see a write call followed by a read call on the same path

---

### Requirement: README contains an Error Handling section
The README SHALL document the standard error envelope (`ok: false`, `error`, optional `error_code`), list the most common error scenarios, and show at least two example error response JSON blocks.

#### Scenario: Developer knows error response shape
- **WHEN** a developer reads the Error Handling section
- **THEN** they SHALL see a JSON example with `ok`, `error`, and `error_code` fields

---

### Requirement: README contains a Development and Testing section
The README SHALL explain how to run the test suite with `pytest tests/ -v`, describe what each test module covers, and include the expected passing/skipping counts from the current suite (41 passed, 1 skipped).

#### Scenario: Developer can run tests immediately
- **WHEN** a developer reads the Development and Testing section
- **THEN** they SHALL have a single command to execute the full test suite

---

### Requirement: README contains a Limitations and Notes section
The README SHALL state: state is in-memory only (resets on restart), the filesystem tool is restricted to `ALLOWED_ROOTS` (default `./data`), and that the server is single-process with no authentication.

#### Scenario: Developer understands security boundary
- **WHEN** a developer reads the Limitations and Notes section
- **THEN** they SHALL understand that file access is sandboxed and that the server has no auth layer
