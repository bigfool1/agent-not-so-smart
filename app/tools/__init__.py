"""app.tools — 工具注册与执行，导入即触发所有工具注册"""
from .registry import get_available_tools, execute_tool, tool

# 导入工具模块 → 触发 @tool 装饰器 → 自动注册到 _registry
from . import calculator      # noqa: F401
from . import current_time    # noqa: F401
from . import web_search      # noqa: F401
from . import file_ops        # noqa: F401
