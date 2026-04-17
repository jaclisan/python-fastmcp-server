from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field


def _build_allowed_roots() -> list[str]:
    raw = os.environ.get("MCP_ALLOWED_ROOTS", "")
    if raw:
        # Use os.pathsep as separator (';' on Windows, ':' on Unix) so that
        # Windows drive letters (e.g. C:\...) are not split on the colon.
        roots = [p.strip() for p in raw.split(os.pathsep) if p.strip()]
    else:
        # Anchor default to project root so it is cwd-independent regardless
        # of how the server is launched (fastmcp run, python -m, etc.).
        # filesystem.py lives at <project_root>/mcp_server/tools/filesystem.py
        _project_root = Path(__file__).resolve().parent.parent.parent
        roots = [str(_project_root / "data")]
    return [str(Path(r).resolve()) for r in roots]


def _get_max_file_size() -> int:
    raw = os.environ.get("MCP_MAX_FILE_SIZE_BYTES", "")
    try:
        return int(raw) if raw else 1_048_576
    except ValueError:
        return 1_048_576


# Resolved at import time (startup).
# Project root is two levels above this file: <root>/mcp_server/tools/filesystem.py
_PROJECT_ROOT: str = str(Path(__file__).resolve().parent.parent.parent)
ALLOWED_ROOTS: list[str] = _build_allowed_roots()
MAX_FILE_SIZE_BYTES: int = _get_max_file_size()


def _validate_path(path: str) -> tuple[str | None, dict | None]:
    """Resolve path and verify it falls within an allowed root.

    Relative paths are resolved against the project root (not the process cwd)
    so that the tool behaves consistently regardless of how the server is launched.

    Returns (resolved_path, None) on success or (None, error_dict) on failure.
    """
    try:
        p = Path(path)
        if not p.is_absolute():
            p = Path(_PROJECT_ROOT) / p
        resolved = os.path.realpath(p)
    except (OSError, ValueError) as exc:
        return None, {"ok": False, "error": str(exc), "error_code": "INVALID_INPUT"}

    for root in ALLOWED_ROOTS:
        # Ensure the root ends with os.sep so that prefix check is directory-exact.
        root_prefix = root if root.endswith(os.sep) else root + os.sep
        if resolved == root or resolved.startswith(root_prefix):
            return resolved, None

    return None, {"ok": False, "error": "path is outside allowed roots", "error_code": "PATH_VIOLATION"}


class ReadWriteFileInput(BaseModel):
    path: str = Field(description="Target file path (relative or absolute)")
    operation: Literal["read", "write"] = Field(description="Operation to perform")
    content: str | None = Field(default=None, description="UTF-8 text content to write (required for write)")
    encoding: str = Field(default="utf-8", description="File encoding")


def read_write_file(
    path: str,
    operation: Literal["read", "write"],
    content: str | None = None,
    encoding: str = "utf-8",
) -> dict:
    """Read or write a local file within the configured allowed roots."""
    if not path:
        return {"ok": False, "error": "path must not be empty", "error_code": "INVALID_INPUT"}

    resolved, err = _validate_path(path)
    if err is not None:
        return err

    if operation == "read":
        try:
            size = os.path.getsize(resolved) # type: ignore
        except FileNotFoundError:
            return {"ok": False, "error": f"file not found: {path}", "error_code": "FILE_NOT_FOUND"}
        except PermissionError:
            return {"ok": False, "error": f"permission denied: {path}", "error_code": "PERMISSION_DENIED"}
        except OSError as exc:
            return {"ok": False, "error": str(exc), "error_code": "IO_ERROR"}

        if size > MAX_FILE_SIZE_BYTES:
            return {"ok": False, "error": "file size exceeds limit", "error_code": "SIZE_EXCEEDED"}

        try:
            file_content = Path(resolved).read_text(encoding=encoding) # type: ignore
        except FileNotFoundError:
            return {"ok": False, "error": f"file not found: {path}", "error_code": "FILE_NOT_FOUND"}
        except PermissionError:
            return {"ok": False, "error": f"permission denied: {path}", "error_code": "PERMISSION_DENIED"}
        except OSError as exc:
            return {"ok": False, "error": str(exc), "error_code": "IO_ERROR"}

        return {
            "ok": True,
            "operation": "read",
            "path": resolved,
            "content": file_content,
            "size_bytes": size,
        }

    # operation == "write"
    if content is None:
        return {"ok": False, "error": "content is required for write operations", "error_code": "INVALID_INPUT"}

    try:
        dest = Path(resolved) # type: ignore
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding=encoding)
        size_bytes = dest.stat().st_size
    except PermissionError:
        return {"ok": False, "error": f"permission denied: {path}", "error_code": "PERMISSION_DENIED"}
    except OSError as exc:
        return {"ok": False, "error": str(exc), "error_code": "IO_ERROR"}

    return {
        "ok": True,
        "operation": "write",
        "path": resolved,
        "size_bytes": size_bytes,
    }
