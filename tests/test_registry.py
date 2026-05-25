"""registry 单元测试：装饰器注册、schema 生成、调度执行"""
import pytest
from pydantic import BaseModel, Field

from app.tools.registry import tool, get_available_tools, execute_tool, _registry


# ── 测试用临时工具 ──────────────────────────

class DummyInput(BaseModel):
    x: int = Field(..., description="A number")


@tool(name="dummy_test_tool", description="A test tool", input_model=DummyInput)
def dummy_handler(params: DummyInput) -> str:
    return f"got {params.x}"


# ── 装饰器注册 ──────────────────────────────

def test_decorator_registers_to_registry():
    entry = _registry.get("dummy_test_tool")
    assert entry is not None
    assert entry["name"] == "dummy_test_tool"
    assert entry["description"] == "A test tool"
    assert entry["input_model"] is DummyInput
    assert entry["function"] is dummy_handler


def test_decorator_returns_function_unchanged():
    """装饰器不改变原函数身份，可直接调用"""
    result = dummy_handler(DummyInput(x=42))
    assert result == "got 42"


# ── execute_tool ────────────────────────────

def test_execute_tool_dispatches():
    result = execute_tool("dummy_test_tool", {"x": 7})
    assert result == "got 7"


def test_execute_tool_unknown_raises():
    with pytest.raises(ValueError, match="not found"):
        execute_tool("no_such_tool", {})


def test_execute_tool_invalid_params_raises():
    with pytest.raises(ValueError, match="Error executing tool"):
        execute_tool("dummy_test_tool", {"wrong": 1})


# ── schema 生成 ─────────────────────────────

def test_get_available_tools_includes_dummy():
    tools = get_available_tools()
    names = [t["function"]["name"] for t in tools]
    assert "dummy_test_tool" in names


def test_dummy_tool_schema_is_valid():
    tools = get_available_tools()
    dummy = next(t for t in tools if t["function"]["name"] == "dummy_test_tool")
    assert dummy["type"] == "function"
    fn = dummy["function"]
    assert fn["description"] == "A test tool"
    assert fn["parameters"]["type"] == "object"
    assert "x" in fn["parameters"]["properties"]
    assert "x" in fn["parameters"]["required"]


# ── 内置工具也注册成功 ─────────────────────

def test_all_builtin_tools_registered():
    tools = get_available_tools()
    names = {t["function"]["name"] for t in tools}
    assert names >= {"calculator", "get_current_time", "web_search", "read_file", "write_file"}
