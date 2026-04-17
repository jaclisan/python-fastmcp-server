import os
import pytest
from pathlib import Path
from unittest import mock

from mcp_server.tools import filesystem as fs_module
from mcp_server.tools.filesystem import read_write_file


@pytest.fixture()
def allowed_tmp(tmp_path, monkeypatch):
    """Point ALLOWED_ROOTS at a temp directory for each test."""
    root = tmp_path / "data"
    root.mkdir()
    monkeypatch.setattr(fs_module, "ALLOWED_ROOTS", [str(root)])
    return root


class TestReadWriteFileSuccessfulRead:
    def test_reads_existing_file(self, allowed_tmp):
        target = allowed_tmp / "results.json"
        target.write_text('{"x": 1}', encoding="utf-8")
        result = read_write_file(path=str(target), operation="read")
        assert result["ok"] is True
        assert result["operation"] == "read"
        assert result["content"] == '{"x": 1}'
        assert result["size_bytes"] == len('{"x": 1}'.encode("utf-8"))

    def test_resolved_absolute_path_in_response(self, allowed_tmp):
        target = allowed_tmp / "out.txt"
        target.write_text("hello", encoding="utf-8")
        result = read_write_file(path=str(target), operation="read")
        assert os.path.isabs(result["path"])


class TestReadWriteFileSuccessfulWrite:
    def test_writes_new_file(self, allowed_tmp):
        target = allowed_tmp / "output.txt"
        result = read_write_file(path=str(target), operation="write", content="hello")
        assert result["ok"] is True
        assert result["operation"] == "write"
        assert target.read_text(encoding="utf-8") == "hello"
        assert result["size_bytes"] == len("hello".encode("utf-8"))

    def test_creates_intermediate_directories(self, allowed_tmp):
        target = allowed_tmp / "sub" / "nested" / "file.txt"
        result = read_write_file(path=str(target), operation="write", content="deep")
        assert result["ok"] is True
        assert target.exists()
        assert target.read_text(encoding="utf-8") == "deep"

    def test_overwrites_existing_file(self, allowed_tmp):
        target = allowed_tmp / "existing.txt"
        target.write_text("old", encoding="utf-8")
        read_write_file(path=str(target), operation="write", content="new")
        assert target.read_text(encoding="utf-8") == "new"


class TestReadWriteFilePathTraversalRejection:
    def test_path_traversal_rejected(self, allowed_tmp, tmp_path):
        outside = tmp_path / "secret.txt"
        outside.write_text("secret", encoding="utf-8")
        result = read_write_file(path=str(outside), operation="read")
        assert result["ok"] is False
        assert result["error_code"] == "PATH_VIOLATION"

    def test_dotdot_traversal_rejected(self, allowed_tmp, tmp_path):
        # Construct a path that looks like it's inside allowed root but traverses up
        traversal = str(allowed_tmp) + "/../../secret"
        result = read_write_file(path=traversal, operation="read")
        assert result["ok"] is False
        assert result["error_code"] == "PATH_VIOLATION"


class TestReadWriteFileSymlinkOutsideRoot:
    def test_symlink_outside_root_rejected(self, allowed_tmp, tmp_path):
        outside = tmp_path / "outside.txt"
        outside.write_text("private", encoding="utf-8")
        link = allowed_tmp / "link.txt"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            pytest.skip("Symlinks not supported on this platform/environment")
        result = read_write_file(path=str(link), operation="read")
        assert result["ok"] is False
        assert result["error_code"] == "PATH_VIOLATION"


class TestReadWriteFileSizeLimit:
    def test_file_within_limit_is_read(self, allowed_tmp, monkeypatch):
        monkeypatch.setattr(fs_module, "MAX_FILE_SIZE_BYTES", 100)
        target = allowed_tmp / "small.txt"
        target.write_text("x" * 50, encoding="utf-8")
        result = read_write_file(path=str(target), operation="read")
        assert result["ok"] is True

    def test_file_exceeding_limit_is_rejected(self, allowed_tmp, monkeypatch):
        monkeypatch.setattr(fs_module, "MAX_FILE_SIZE_BYTES", 10)
        target = allowed_tmp / "big.txt"
        target.write_text("x" * 100, encoding="utf-8")
        result = read_write_file(path=str(target), operation="read")
        assert result["ok"] is False
        assert result["error_code"] == "SIZE_EXCEEDED"


class TestReadWriteFileNotFound:
    def test_read_missing_file_returns_error(self, allowed_tmp):
        missing = allowed_tmp / "missing.txt"
        result = read_write_file(path=str(missing), operation="read")
        assert result["ok"] is False
        assert result["error_code"] == "FILE_NOT_FOUND"


class TestReadWriteFileMissingContent:
    def test_write_without_content_returns_error(self, allowed_tmp):
        target = allowed_tmp / "x.txt"
        result = read_write_file(path=str(target), operation="write", content=None)
        assert result["ok"] is False
        assert result["error_code"] == "INVALID_INPUT"
        assert "content is required" in result["error"]
