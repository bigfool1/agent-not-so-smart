"""純單元測試：工具函數、schema 格式、execute_tool 調度"""
import pytest
from app.tools import (
    add, subtract, multiply, divide, get_weather,
    get_available_tools, execute_tool,
)


# ── 工具函數 ──────────────────────────────

def test_add():
    assert add(1, 2) == 3


def test_subtract():
    assert subtract(5, 3) == 2


def test_multiply():
    assert multiply(3, 4) == 12


def test_divide():
    assert divide(10, 2) == 5.0


def test_divide_by_zero_raises():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        divide(1, 0)


def test_get_weather():
    result = get_weather("Beijing")
    assert "Beijing" in result
    assert "sunny" in result


# ── execute_tool 調度 ─────────────────────

def test_execute_tool_add():
    result = execute_tool("add", {"a": 3, "b": 4})
    assert result == 7


def test_execute_tool_unknown_raises():
    with pytest.raises(ValueError, match="Unknown tool"):
        execute_tool("nonexistent", {})


# ── tool schema 格式 ──────────────────────

def test_all_tools_have_type_function():
    tools = get_available_tools()
    for t in tools:
        assert t["type"] == "function", f"{t['name']} 缺少 type='function'"


def test_all_tools_have_required_fields():
    tools = get_available_tools()
    for t in tools:
        assert "type" in t
        assert t["type"] == "function"
        fn = t["function"]
        assert "name" in fn
        assert "description" in fn
        assert "parameters" in fn


def test_tool_count():
    tools = get_available_tools()
    assert len(tools) == 5
