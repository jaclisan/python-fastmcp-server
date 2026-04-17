# MCP Interaction Guide

A step-by-step technical reference for running and interacting with the `python-fastmcp-server`
MCP server locally. This guide covers the full interaction lifecycle: server startup, the
mandatory MCP initialization handshake, tool discovery, tool invocation, error handling, and
local debugging with the FastMCP inspector.

**This is not a marketing document.** Every code block is executable and every JSON payload is
a real message you can send to the server.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Setup](#2-setup)
3. [Directory Structure](#3-directory-structure)
4. [Starting the Server](#4-starting-the-server)
5. [MCP Initialization Handshake](#5-mcp-initialization-handshake)
6. [Tool Discovery — `tools/list`](#6-tool-discovery--toolslist)
7. [Tool Invocation — `run_simulation`](#7-tool-invocation--run_simulation)
8. [Tool Invocation — `get_state`](#8-tool-invocation--get_state)
9. [Tool Invocation — `read_write_file`](#9-tool-invocation--read_write_file)
10. [Error Handling](#10-error-handling)
11. [Local Debugging with FastMCP Inspector](#11-local-debugging-with-fastmcp-inspector)

---

## 1. Prerequisites

| Requirement | Minimum version | Notes |
|---|---|---|
| Python | 3.11 | 3.13 recommended |
| FastMCP | 2.0 | Installed via `requirements.txt` |
| pip | Any recent | Included with Python |
| Node.js | 18+ | Only required for `fastmcp dev` inspector (§11) |

No external services, databases, or network access are required. The server runs entirely
in-process and communicates over stdio.

---

## 2. Setup

```bash
# Clone or enter the project directory
cd customMPC

# Create a virtual environment
python -m venv .venv

# Activate — bash / zsh
source .venv/bin/activate

# Activate — PowerShell
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

---

## 3. Directory Structure

```
customMPC/
├── mcp_server/
│   ├── __init__.py
│   ├── __main__.py          # Entry point: python -m mcp_server
│   ├── server.py            # FastMCP app + tool registration
│   ├── state.py             # SimulationState singleton
│   └── tools/
│       ├── simulation.py    # run_simulation handler
│       ├── state_query.py   # get_state handler
│       └── filesystem.py    # read_write_file handler
├── tests/                   # pytest suite (41 passed, 1 skipped)
├── data/                    # Default allowed root for read_write_file
├── requirements.txt
└── README.md
```

---

## 4. Starting the Server

The server exposes an MCP interface over **stdio transport**. It reads
newline-delimited JSON-RPC 2.0 messages from stdin and writes responses to stdout.

### Primary command

```bash
fastmcp run mcp_server/server.py
```

### Alternative command

```bash
python -m mcp_server
```

Both commands produce identical behavior: the server starts, registers the three tools, and
blocks waiting for input. **There is no startup banner, no log output, and no prompt.** A
process that appears to hang is operating correctly — it is waiting for a JSON-RPC message.

> **Important:** The server process must remain running while you interact with it. Open a
> dedicated terminal for the server, and send messages from a separate terminal or client.

---

## 5. MCP Initialization Handshake

**MCP requires a three-step initialization handshake before any tool calls are valid.**
Sending `tools/list` or `tools/call` before the handshake completes returns:

```json
{"jsonrpc":"2.0","id":1,"error":{"code":-32602,"message":"Invalid request parameters","data":""}}
```

All messages are sent as single-line JSON strings followed by a newline (`\n`).

---

### Step 1 — Send `initialize` request

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
```

**Expected response:**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "capabilities": {
      "tools": {}
    },
    "serverInfo": {
      "name": "python-fastmcp-server",
      "version": "1.0.0"
    }
  }
}
```

The server confirms its protocol version, announces its capabilities, and identifies itself
via `serverInfo`.

---

### Step 2 — Send `notifications/initialized` notification

```json
{"jsonrpc":"2.0","method":"notifications/initialized","params":{}}
```

This is a **notification** (no `id` field). The server does not respond to it. Sending this
completes the handshake. The connection is now ready for tool calls.

---

### Handshake complete

After Step 2, the server is ready to accept `tools/list` and `tools/call` requests.

> **Note:** The `notifications/initialized` notification has no `"id"` field. Notifications
> by definition do not receive a response. Do not wait for one.

---

## 6. Tool Discovery — `tools/list`

**Request:**

```json
{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}
```

**Response:**

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "tools": [
      {
        "name": "run_simulation",
        "description": "Execute a simulation sequence, advancing the shared state by the given number of steps.",
        "inputSchema": {
          "type": "object",
          "title": "RunSimulationInput",
          "properties": {
            "steps": {
              "type": "integer",
              "description": "Number of simulation steps to advance",
              "minimum": 1,
              "maximum": 100
            },
            "input_value": {
              "type": "number",
              "description": "Scalar input fed into each step",
              "default": 1.0,
              "minimum": 0.0
            },
            "reset": {
              "type": "boolean",
              "description": "If true, reset state to initial values before running",
              "default": false
            }
          },
          "required": ["steps"]
        }
      },
      {
        "name": "get_state",
        "description": "Return the current simulation state. Read-only — does not modify any server-side state.",
        "inputSchema": {
          "type": "object",
          "properties": {}
        }
      },
      {
        "name": "read_write_file",
        "description": "Read or write a local file within the configured allowed roots.",
        "inputSchema": {
          "type": "object",
          "title": "ReadWriteFileInput",
          "properties": {
            "path": {
              "type": "string",
              "description": "Target file path (relative or absolute)"
            },
            "operation": {
              "type": "string",
              "enum": ["read", "write"],
              "description": "Operation to perform"
            },
            "content": {
              "anyOf": [{"type": "string"}, {"type": "null"}],
              "default": null,
              "description": "UTF-8 text content to write (required for write)"
            },
            "encoding": {
              "type": "string",
              "description": "File encoding",
              "default": "utf-8"
            }
          },
          "required": ["path", "operation"]
        }
      }
    ]
  }
}
```

### Reading the input schema

Each tool's `inputSchema` is a standard JSON Schema object:

- `properties` — all accepted parameters with their types, descriptions, and constraints
- `required` — parameters that must be supplied (all others have defaults)
- `minimum` / `maximum` — numeric range constraints enforced server-side
- `enum` — the only accepted values for that field
- `anyOf: [string, null]` — optional string parameter (omit or pass `null`)

---

## 7. Tool Invocation — `run_simulation`

`run_simulation` is a **stateful** tool. Each call advances the shared in-memory
`SimulationState` singleton. State persists across calls for the lifetime of the server process
and resets to `{step: 0, value: 0.0, history: []}` on server restart.

### Input parameters

| Parameter | Type | Required | Default | Constraints | Description |
|---|---|---|---|---|---|
| `steps` | integer | Yes | — | 1 – 100 | Steps to advance |
| `input_value` | number | No | `1.0` | ≥ 0.0 | Value added per step |
| `reset` | boolean | No | `false` | — | Reset state before running |

### Basic call (state starts at zero)

**Before:** `{step: 0, value: 0.0, history: []}`

**Request:**

```json
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"run_simulation","arguments":{"steps":3,"input_value":1.0}}}
```

**Response:**

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"ok\": true, \"steps_executed\": 3, \"state\": {\"step\": 3, \"value\": 3.0, \"history\": [1.0, 2.0, 3.0]}, \"metadata\": {\"duration_ms\": 0.041, \"reset_applied\": false}}"
      }
    ],
    "isError": false
  }
}
```

**After:** `{step: 3, value: 3.0, history: [1.0, 2.0, 3.0]}`

> **State progression:** each step computes `value += input_value` and appends the new value
> to `history`. After 3 steps with `input_value=1.0` starting from `value=0.0`:
> step 1 → 1.0, step 2 → 2.0, step 3 → 3.0.

> **Tool responses** are JSON-encoded strings inside `content[0].text`. Parse the `text` field
> to access the tool's return value.

### Using `reset: true`

Calling with `reset: true` clears `step`, `value`, and `history` to their initial values
**before** the new steps execute. This is useful for starting a fresh simulation without
restarting the server.

**Request:**

```json
{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"run_simulation","arguments":{"steps":2,"input_value":5.0,"reset":true}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": true,
  "steps_executed": 2,
  "state": {"step": 2, "value": 10.0, "history": [5.0, 10.0]},
  "metadata": {"duration_ms": 0.038, "reset_applied": true}
}
```

`reset_applied: true` in `metadata` confirms the reset occurred.

---

## 8. Tool Invocation — `get_state`

`get_state` is a **read-only** tool. It returns the current simulation state without
modifying it. No input parameters are required.

**Request:**

```json
{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"get_state","arguments":{}}}
```

**Response** (continuing from the `run_simulation` example in §7):

```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "{\"ok\": true, \"state\": {\"step\": 3, \"value\": 3.0, \"history\": [1.0, 2.0, 3.0]}}"
      }
    ],
    "isError": false
  }
}
```

`get_state` can be called at any point. It reflects whatever state was last written by
`run_simulation`. Calling it multiple times without an intervening `run_simulation` returns
the same value.

---

## 9. Tool Invocation — `read_write_file`

`read_write_file` reads or writes text files on the local filesystem. All paths are
**sandboxed** to the configured allowed roots (see §9.3).

### Input parameters

| Parameter | Type | Required | Default | Description |
|---|---|---|---|---|
| `path` | string | Yes | — | Target file path (relative or absolute) |
| `operation` | `"read"` \| `"write"` | Yes | — | Operation to perform |
| `content` | string | Only for `write` | `null` | UTF-8 text to write |
| `encoding` | string | No | `"utf-8"` | File encoding |

### Write a file

**Request:**

```json
{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"read_write_file","arguments":{"path":"data/hello.txt","operation":"write","content":"Hello, MCP!\n"}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": true,
  "operation": "write",
  "path": "/absolute/path/to/data/hello.txt",
  "size_bytes": 12
}
```

The `path` in the response is always the **resolved absolute path**.

### Read the same file

**Request:**

```json
{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"read_write_file","arguments":{"path":"data/hello.txt","operation":"read"}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": true,
  "operation": "read",
  "path": "/absolute/path/to/data/hello.txt",
  "content": "Hello, MCP!\n",
  "size_bytes": 12
}
```

The `content` field contains the exact bytes that were written.

### Path sandbox and `MCP_ALLOWED_ROOTS`

By default, the only allowed root is the `data/` directory inside the project root
(`C:\Workspace\customMPC\data` on this machine), resolved from the location of `filesystem.py`
at import time — **not** from the process cwd. Any path that resolves outside this boundary
returns a `PATH_VIOLATION` error.

**Attempting to read a file outside the sandbox:**

```json
{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"read_write_file","arguments":{"path":"/etc/passwd","operation":"read"}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": false,
  "error": "path is outside allowed roots",
  "error_code": "PATH_VIOLATION"
}
```

To expand the sandbox, set `MCP_ALLOWED_ROOTS` before starting the server.

> **Critical — separator is platform-specific:**
> - **Windows**: use **semicolons** (`;`). A colon splits drive letters (`C:\path` → `C` + `\path`) causing silent `PATH_VIOLATION` errors.
> - **Linux / macOS**: use **colons** (`:`).
> - Always use **absolute paths**.

**Linux / macOS:**
```bash
export MCP_ALLOWED_ROOTS="/home/user/project/data:/tmp/mcp-scratch"
fastmcp run mcp_server/server.py
```

**Windows (PowerShell):**
```powershell
$env:MCP_ALLOWED_ROOTS = "C:\Workspace\customMPC\data;C:\Temp\mcp-scratch"
fastmcp run mcp_server/server.py
```

To unset a previously set value (Windows):
```powershell
Remove-Item Env:MCP_ALLOWED_ROOTS -ErrorAction SilentlyContinue
```

To change the maximum readable file size (default 1 MiB):

```bash
export MCP_MAX_FILE_SIZE_BYTES=10485760   # 10 MiB
```

---

## 10. Error Handling

All tool errors use a consistent envelope:

```json
{
  "ok": false,
  "error": "<human-readable message>",
  "error_code": "<machine-readable code>"
}
```

This JSON object is returned as the `text` field inside `content[0]` — the MCP envelope
itself (outer `isError`) is always `false` because the server handled the request; the tool
itself reported the error.

### Example 1 — invalid `steps` value (`run_simulation`)

**Request:**

```json
{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"run_simulation","arguments":{"steps":0}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": false,
  "error": "steps must be between 1 and 100"
}
```

### Example 2 — file not found (`read_write_file`)

**Request:**

```json
{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"read_write_file","arguments":{"path":"data/nonexistent.txt","operation":"read"}}}
```

**Response `text` field (parsed):**

```json
{
  "ok": false,
  "error": "file not found: data/nonexistent.txt",
  "error_code": "FILE_NOT_FOUND"
}
```

### `read_write_file` error codes

| Code | Meaning |
|---|---|
| `PATH_VIOLATION` | Path resolves outside all configured `ALLOWED_ROOTS` |
| `FILE_NOT_FOUND` | File does not exist (read) |
| `PERMISSION_DENIED` | OS permission denied on the path |
| `SIZE_EXCEEDED` | File exceeds `MCP_MAX_FILE_SIZE_BYTES` (read) |
| `INVALID_INPUT` | Empty path, missing `content` on write, or unresolvable path |
| `IO_ERROR` | Unclassified OS I/O error |

---

## 11. Local Debugging with FastMCP Inspector

`fastmcp dev` launches the **MCP Inspector** — a browser-based interactive UI that connects
to your server, manages the initialization handshake automatically, and lets you call tools
without writing JSON manually.

```bash
fastmcp dev mcp_server/server.py
```

> **Requires Node.js 18+.** The inspector is a Node.js application bundled with the FastMCP
> CLI. If Node.js is not installed, `fastmcp dev` will fail with a `node: command not found`
> error.

Once started, the command prints a local URL (typically `http://localhost:5173`). Open it in
a browser. You will see:

- **Tools** tab — lists all registered tools with their schemas
- **Call** panel — fill in parameters and submit; the inspector formats the JSON-RPC message,
  sends it, and displays the parsed response
- **History** — shows all sent/received messages including the handshake

The inspector is the recommended way to explore and test the server interactively. Use raw
stdio (§5–§9) when you need reproducible, scriptable, or automated interactions.

---

## Schema reference

For the authoritative normative requirements governing each capability, see
[`openspec/specs/`](../openspec/specs/):

- [`mcp-server-core/`](../openspec/specs/mcp-server-core/spec.md) — server lifecycle, transport
- [`simulation-tool/`](../openspec/specs/simulation-tool/spec.md) — `run_simulation` behavior
- [`state-query-tool/`](../openspec/specs/state-query-tool/spec.md) — `get_state` behavior
- [`filesystem-tool/`](../openspec/specs/filesystem-tool/spec.md) — `read_write_file` behavior
