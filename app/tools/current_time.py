"""获取当前日期和时间"""
from datetime import datetime

from pydantic import BaseModel

from .registry import tool


class GetCurrentTimeInput(BaseModel):
    pass


@tool(
    name="get_current_time",
    description="Returns the current date and time as a string.",
    input_model=GetCurrentTimeInput,
)
def get_current_time(params: GetCurrentTimeInput) -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
