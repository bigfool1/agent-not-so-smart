"""新增工具测试：web_search、read_file、write_file"""
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from app.tools.sandbox import PROJECT_ROOT
from app.tools.web_search import web_search, WebSearchInput
from app.tools.file_ops import read_file, write_file, ReadFileInput, WriteFileInput


# ── web_search ──────────────────────────────

def test_web_search_mock():
    """验证 web_search 调用 httpx 并返回结果"""
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "AbstractText": "Test abstract result",
        "RelatedTopics": [],
    }

    with patch("app.tools.web_search.httpx.get") as mock_get:
        mock_get.return_value = mock_resp
        result = web_search(WebSearchInput(query="test"))

    assert "Test abstract result" in result
    mock_get.assert_called_once()


def test_web_search_no_abstract_uses_related():
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "AbstractText": "",
        "RelatedTopics": [
            {"Text": "Result 1"},
            {"Text": "Result 2"},
        ],
    }

    with patch("app.tools.web_search.httpx.get") as mock_get:
        mock_get.return_value = mock_resp
        result = web_search(WebSearchInput(query="test"))

    assert "Result 1" in result
    assert "Result 2" in result


def test_web_search_no_results():
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"AbstractText": "", "RelatedTopics": []}

    with patch("app.tools.web_search.httpx.get") as mock_get:
        mock_get.return_value = mock_resp
        result = web_search(WebSearchInput(query="xyzzy"))

    assert "No results found" in result


def test_web_search_network_error_returns_string():
    import httpx

    with patch("app.tools.web_search.httpx.get") as mock_get:
        mock_get.side_effect = httpx.RequestError("timeout")
        result = web_search(WebSearchInput(query="test"))

    assert "network error" in result.lower()


# ── read_file ───────────────────────────────

def test_read_file_success():
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".txt", dir=PROJECT_ROOT, delete=False
    ) as f:
        f.write("hello sandbox")
        tmp_path = f.name

    try:
        result = read_file(ReadFileInput(path=Path(tmp_path).name))
        assert result == "hello sandbox"
    finally:
        Path(tmp_path).unlink()


def test_read_file_nonexistent_raises():
    with pytest.raises(FileNotFoundError, match="File not found"):
        read_file(ReadFileInput(path="this_file_does_not_exist_xyz.txt"))


def test_read_file_outside_sandbox_raises():
    with pytest.raises(ValueError, match="outside the project sandbox"):
        read_file(ReadFileInput(path="/etc/passwd"))


# ── write_file ──────────────────────────────

def test_write_file_success():
    test_path = PROJECT_ROOT / "test_write_output.txt"
    try:
        result = write_file(WriteFileInput(path="test_write_output.txt", content="bar"))
        assert "Successfully wrote" in result
        assert test_path.read_text() == "bar"
    finally:
        test_path.unlink(missing_ok=True)


def test_write_file_creates_parent_dirs():
    nested = PROJECT_ROOT / "tmp_test_dir" / "nested" / "file.txt"
    try:
        result = write_file(WriteFileInput(
            path="tmp_test_dir/nested/file.txt", content="deep"
        ))
        assert "Successfully wrote" in result
        assert nested.read_text() == "deep"
    finally:
        import shutil
        shutil.rmtree(PROJECT_ROOT / "tmp_test_dir", ignore_errors=True)


def test_write_file_overwrites_existing():
    test_path = PROJECT_ROOT / "test_overwrite.txt"
    try:
        test_path.write_text("old")
        result = write_file(WriteFileInput(path="test_overwrite.txt", content="new"))
        assert "Successfully wrote" in result
        assert test_path.read_text() == "new"
    finally:
        test_path.unlink(missing_ok=True)


def test_write_file_outside_sandbox_raises():
    with pytest.raises(ValueError, match="outside the project sandbox"):
        write_file(WriteFileInput(path="/etc/cant_write_here", content="nope"))
