"""文件读写工具：限制在项目目录内的安全文件操作"""
from pydantic import BaseModel, Field

from .registry import tool
from .sandbox import resolve_sandbox_path


class ReadFileInput(BaseModel):
    path: str = Field(..., description="Path to the file, relative to project root or absolute")


class WriteFileInput(BaseModel):
    path: str = Field(..., description="Path to write to, relative to project root or absolute")
    content: str = Field(..., description="Content to write to the file")


@tool(
    name="read_file",
    description="Read the contents of a file within the project sandbox directory.",
    input_model=ReadFileInput,
)
def read_file(params: ReadFileInput) -> str:
    resolved = resolve_sandbox_path(params.path)
    if not resolved.exists():
        raise FileNotFoundError(f"File not found: {params.path}")
    if not resolved.is_file():
        raise ValueError(f"Not a file: {params.path}")
    return resolved.read_text(encoding="utf-8")


@tool(
    name="write_file",
    description="Write content to a file within the project sandbox. Creates parent directories if needed.",
    input_model=WriteFileInput,
)
def write_file(params: WriteFileInput) -> str:
    resolved = resolve_sandbox_path(params.path)
    resolved.parent.mkdir(parents=True, exist_ok=True)
    resolved.write_text(params.content, encoding="utf-8")
    return f"Successfully wrote {len(params.content)} bytes to {resolved}"
