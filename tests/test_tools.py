"""工具函数的单元测试"""
import pytest
from app.tools import get_available_tools, execute_tool
from app.tools.calculator import calculator, CalculatorInput
from app.tools.current_time import get_current_time, GetCurrentTimeInput


# ── calculator ─────────────────────────────

def test_calculator_basic():
    assert calculator(CalculatorInput(expression="1 + 2")) == 3


def test_calculator_complex():
    assert calculator(CalculatorInput(expression="(3 + 5) * 2 - 4 / 2")) == 14.0


def test_calculator_invalid_raises():
    with pytest.raises(ValueError, match="Invalid expression"):
        calculator(CalculatorInput(expression="1 / 0 +"))


# ── get_current_time ───────────────────────

def test_get_current_time_format():
    result = get_current_time(GetCurrentTimeInput())
    parts = result.split(" ")
    assert len(parts) == 2
    date_part, time_part = parts
    assert len(date_part.split("-")) == 3
    assert len(time_part.split(":")) == 3


# ── execute_tool 调度 ───────────────────────

def test_execute_tool_calculator():
    result = execute_tool("calculator", {"expression": "3 * 7"})
    assert result == 21


def test_execute_tool_get_current_time():
    result = execute_tool("get_current_time", {})
    assert isinstance(result, str)
    assert len(result) == 19


def test_execute_tool_unknown_raises():
    with pytest.raises(ValueError, match="not found"):
        execute_tool("nonexistent", {})


def test_execute_tool_invalid_params_raises():
    with pytest.raises(ValueError, match="Error executing tool"):
        execute_tool("calculator", {"wrong_param": "x"})


# ── tool schema 格式 ────────────────────────

def test_all_tools_have_type_function():
    tools = get_available_tools()
    for t in tools:
        assert t["type"] == "function"


def test_all_tools_have_required_fields():
    tools = get_available_tools()
    for t in tools:
        assert t["type"] == "function"
        fn = t["function"]
        assert "name" in fn
        assert "description" in fn
        assert "parameters" in fn


def test_tool_count():
    tools = get_available_tools()
    # 内置工具至少 5 个（test_registry 可能注入额外工具）
    assert len(tools) >= 5


# ── pydantic input models ──────────────────

def test_calculator_input_valid():
    model = CalculatorInput(expression="1 + 2")
    assert model.expression == "1 + 2"


def test_calculator_input_missing_required():
    with pytest.raises(Exception):
        CalculatorInput()


def test_get_current_time_input():
    model = GetCurrentTimeInput()
    assert model.model_dump() == {}
