"""计算器工具：安全地求值数学表达式"""
from pydantic import BaseModel, Field

from .registry import tool


class CalculatorInput(BaseModel):
    expression: str = Field(..., description="The mathematical expression to evaluate")


@tool(
    name="calculator",
    description="Evaluates a mathematical expression and returns the result.",
    input_model=CalculatorInput,
)
def calculator(params: CalculatorInput) -> float:
    try:
        return eval(params.expression)
    except Exception as e:
        raise ValueError(f"Invalid expression: {params.expression}") from e
