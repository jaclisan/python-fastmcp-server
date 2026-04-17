## ADDED Requirements

### Requirement: Tool is registered as `read_write_file`
The filesystem tool SHALL be registered with the name `read_write_file`. Its MCP `inputSchema` SHALL be derived from the following Pydantic model fields:

| Field | Type | Required | Constraints | Description |
|---|---|---|---|---|
| `path` | `string` | yes | non-empty, relative or absolute | Target file path |
| `operation` | `string` | yes | enum: `"read"`, `"write"` | Operation to perform |
| `content` | `string` | no | required when `operation == "write"` | UTF-8 text content to write |
| `encoding` | `string` | no | default `"utf-8"` | File encoding for read/write |

**Success response schema (read)**:
```json
{
  "ok": true,
  "operation": "read",
  "path": "<resolved_absolute_path>",
  "content": "<file_content_string>",
  "size_bytes": <integer>
}
```

**Success response schema (write)**:
```json
{
  "ok": true,
  "operation": "write",
  "path": "<resolved_absolute_path>",
  "size_bytes": <integer>
}
```

**Error response schema**:
```json
{
  "ok": false,
  "error": "<human-readable description>",
  "error_code": "<PATH_VIOLATION | FILE_NOT_FOUND | PERMISSION_DENIED | SIZE_EXCEEDED | INVALID_INPUT | IO_ERROR>"
}
```

#### Scenario: Successful file read
- **WHEN** `read_write_file` is called with `{"path": "data/results.json", "operation": "read"}`
- **THEN** the server SHALL return `{"ok": true, "operation": "read", "path": "<abs_path>", "content": "<file_text>", "size_bytes": <N>}`

#### Scenario: Successful file write
- **WHEN** `read_write_file` is called with `{"path": "data/output.txt", "operation": "write", "content": "hello"}`
- **THEN** the server SHALL write `"hello"` to the file (creating it if absent), and return `{"ok": true, "operation": "write", "path": "<abs_path>", "size_bytes": 5}`

#### Scenario: Write creates intermediate directories
- **WHEN** `read_write_file` is called with a path whose parent directory does not exist
- **THEN** the server SHALL create all intermediate directories before writing

#### Scenario: Missing `content` on write
- **WHEN** `read_write_file` is called with `{"path": "data/x.txt", "operation": "write"}` (no `content`)
- **THEN** the server SHALL return `{"ok": false, "error": "content is required for write operations", "error_code": "INVALID_INPUT"}`

---

### Requirement: File access is restricted to the configured allowlist
The server SHALL maintain an `ALLOWED_ROOTS` configuration (default: `["./data"]`, overridable via `MCP_ALLOWED_ROOTS` environment variable as a colon-separated list of paths). Before performing any I/O, the server SHALL resolve the requested `path` to an absolute path using `os.path.realpath` and verify it starts with at least one allowed root prefix. Any path that fails this check SHALL be rejected.

#### Scenario: Path within allowed root is permitted
- **WHEN** `read_write_file` is called with a path that resolves inside `./data/`
- **THEN** the server SHALL proceed with the I/O operation

#### Scenario: Path traversal attempt is rejected
- **WHEN** `read_write_file` is called with `{"path": "../../etc/passwd", "operation": "read"}`
- **THEN** the server SHALL return `{"ok": false, "error": "path is outside allowed roots", "error_code": "PATH_VIOLATION"}` without performing any I/O

#### Scenario: Symlink pointing outside allowlist is rejected
- **WHEN** the requested path resolves (after symlink resolution) to a directory outside all allowed roots
- **THEN** the server SHALL return `{"ok": false, "error_code": "PATH_VIOLATION"}`

---

### Requirement: File reads are subject to a maximum size limit
The server SHALL reject read requests for files whose size exceeds `MAX_FILE_SIZE_BYTES` (default: `1_048_576` bytes / 1 MiB, overridable via `MCP_MAX_FILE_SIZE_BYTES` environment variable).

#### Scenario: File within size limit is read successfully
- **WHEN** `read_write_file` is called for a file of size <= 1 MiB
- **THEN** the server SHALL return the full file content

#### Scenario: File exceeding size limit is rejected
- **WHEN** `read_write_file` is called for a file larger than `MAX_FILE_SIZE_BYTES`
- **THEN** the server SHALL return `{"ok": false, "error": "file size exceeds limit", "error_code": "SIZE_EXCEEDED"}` without reading the file content

---

### Requirement: File not found returns structured error
The server SHALL handle missing files as a distinct recoverable error rather than propagating a Python `FileNotFoundError`.

#### Scenario: Read of non-existent file
- **WHEN** `read_write_file` is called with `{"path": "data/missing.txt", "operation": "read"}` and the file does not exist
- **THEN** the server SHALL return `{"ok": false, "error": "file not found: data/missing.txt", "error_code": "FILE_NOT_FOUND"}`
