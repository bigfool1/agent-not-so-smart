"""工具注册中心：装饰器注册 + schema 生成 + 调度执行"""
from typing import Any, Callable

from pydantic import BaseModel

_registry: dict[str, dict] = {}


def tool(name: str, description: str, input_model: type[BaseModel]):
    """装饰器工厂：将函数注册为 agent 工具"""

    def decorator(fn: Callable) -> Callable:
        _registry[name] = {
            "name": name,
            "description": description,
            "input_model": input_model,
            "function": fn,
        }
        return fn

    return decorator


def _model_to_openai_tool(entry: dict) -> dict:
    """把 pydantic 模型转成 OpenAI function calling 的 JSON Schema"""
    schema = entry["input_model"].model_json_schema()
    return {
        "type": "function",
        "function": {
            "name": entry["name"],
            "description": entry["description"],
            "parameters": {
                prop: schema[prop]
                for prop in ("type", "properties", "required")
                if prop in schema
            },
        },
    }


def get_available_tools() -> list[dict]:
    return [_model_to_openai_tool(t) for t in _registry.values()]


def execute_tool(tool_name: str, parameters: dict) -> Any:
    entry = _registry.get(tool_name)
    if entry is None:
        raise ValueError(f"Tool '{tool_name}' not found")
    try:
        model = entry["input_model"](**parameters)
        return entry["function"](model)
    except Exception as e:
        raise ValueError(f"Error executing tool '{tool_name}': {str(e)}") from e
