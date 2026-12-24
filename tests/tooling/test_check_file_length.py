"""文件长度守卫的自测

这是什么：构造超限与未超限的文件，验证 scripts/check_file_length.py 会失败或放行
属于哪层：tests/tooling，仓库工具测试，不碰 ai_human 运行时
允许依赖：标准库、pytest、scripts.check_file_length
对外暴露：无
刻意不做：不测行数上限以外的规范，也不改仓库里的真实文件
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from scripts.check_file_length import MAX_FILE_LINES, main

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "check_file_length.py"


def _write_lines(path: Path, count: int) -> None:
    """写一个正好 count 行、内容无意义的 Python 文件。"""
    path.write_text("".join(f"X{index} = {index}\n" for index in range(count)), encoding="utf-8")


def test_file_over_limit_exits_nonzero(tmp_path: Path) -> None:
    """超过硬上限时，脚本进程退出码必须非零，并指出是哪个文件。"""
    _write_lines(tmp_path / "over_limit.py", MAX_FILE_LINES + 1)
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(tmp_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "over_limit.py" in result.stderr
    assert str(MAX_FILE_LINES) in result.stderr


def test_file_at_limit_passes(tmp_path: Path) -> None:
    """正好等于硬上限的文件应放行：上限含等号。"""
    _write_lines(tmp_path / "at_limit.py", MAX_FILE_LINES)
    assert main([str(tmp_path)]) == 0


def test_missing_root_is_not_a_failure(tmp_path: Path) -> None:
    """目录不存在时没有可检查的文件，不算失败（避免误炸 CI）。"""
    assert main([str(tmp_path / "not_created")]) == 0


@pytest.mark.parametrize("count", [1, MAX_FILE_LINES])
def test_short_files_pass(tmp_path: Path, count: int) -> None:
    """1 行与恰好到上限的文件都必须通过。"""
    _write_lines(tmp_path / "short.py", count)
    assert main([str(tmp_path)]) == 0
