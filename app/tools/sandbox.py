"""文件操作沙箱：限制所有文件读写必须发生在项目目录内"""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def resolve_sandbox_path(user_path: str) -> Path:
    """将用户输入路径解析到项目目录内，越界则抛 ValueError"""
    p = Path(user_path)
    if not p.is_absolute():
        p = PROJECT_ROOT / p
    resolved = p.resolve()
    try:
        resolved.relative_to(PROJECT_ROOT)
    except ValueError:
        raise ValueError(
            f"Path '{user_path}' is outside the project sandbox"
        ) from None
    return resolved
