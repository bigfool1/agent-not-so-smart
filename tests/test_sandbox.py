"""路径沙箱单元测试"""
import tempfile
from pathlib import Path

import pytest

from app.tools.sandbox import PROJECT_ROOT, resolve_sandbox_path


def test_project_root_exists():
    assert PROJECT_ROOT.is_dir()


def test_relative_path_resolves_under_root():
    resolved = resolve_sandbox_path("README.md")
    assert resolved == (PROJECT_ROOT / "README.md").resolve()


def test_absolute_path_within_sandbox():
    f = PROJECT_ROOT / "AGENTS.md"
    resolved = resolve_sandbox_path(str(f))
    assert resolved == f.resolve()


def test_path_outside_sandbox_raises():
    with pytest.raises(ValueError, match="outside the project sandbox"):
        resolve_sandbox_path("/etc/passwd")


def test_parent_traversal_raises():
    with pytest.raises(ValueError, match="outside the project sandbox"):
        resolve_sandbox_path("../../../etc/passwd")


def test_nonexistent_path_allowed():
    """不存在的路径（如即将写入的文件）应该允许解析"""
    resolved = resolve_sandbox_path("nonexistent_file.txt")
    assert str(PROJECT_ROOT) in str(resolved)
