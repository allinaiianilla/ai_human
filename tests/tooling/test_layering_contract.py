"""依赖方向契约的自测

这是什么：在临时目录构造一个故意违规的 fixture 包，跑 import-linter，证明契约真的在拦人
属于哪层：tests/tooling，仓库工具测试，不碰 ai_human 运行时
允许依赖：标准库、pytest、lint-imports 可执行文件
对外暴露：无
刻意不做：不验证真实仓库的导入图（那是 make check 的 deps 目标），不改仓库文件
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

FIXTURE_PACKAGE = "fixture_organs"

CONTRACT_FILE = f"""[importlinter]
root_package = {FIXTURE_PACKAGE}

[importlinter:contract:layers]
name = 器官分层单向依赖
type = layers
layers =
    {FIXTURE_PACKAGE}.app
    {FIXTURE_PACKAGE}.hands
    {FIXTURE_PACKAGE}.core

[importlinter:contract:roles]
name = 角色卡只读数据，禁止被 import
type = forbidden
source_modules =
    {FIXTURE_PACKAGE}
forbidden_modules =
    {FIXTURE_PACKAGE}.roles
"""


def _lint_imports_executable() -> str:
    """找到 lint-imports：优先取当前解释器同目录的那份，退回 PATH。"""
    beside_python = Path(sys.executable).with_name("lint-imports")
    if beside_python.is_file():
        return str(beside_python)
    found = shutil.which("lint-imports")
    if found is None:
        pytest.fail("找不到 lint-imports，请先在仓库里执行 make install")
    return found


def _write(path: Path, content: str) -> None:
    """写文件并补齐父目录。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _build_fixture(workdir: Path, core_source: str) -> Path:
    """在 workdir 里造一个最小分层包，core_source 决定 core 层是否越界 import。"""
    package = workdir / FIXTURE_PACKAGE
    _write(package / "__init__.py", "")
    _write(package / "app.py", f"import {FIXTURE_PACKAGE}.core\n")
    _write(package / "hands" / "__init__.py", "")
    _write(package / "roles" / "__init__.py", "")
    _write(package / "core" / "__init__.py", core_source)
    _write(workdir / ".importlinter", CONTRACT_FILE)
    return workdir


def _run_contract(workdir: Path) -> subprocess.CompletedProcess[str]:
    """在 workdir 里跑一次 import-linter，返回进程结果。"""
    environment = {**os.environ, "PYTHONPATH": str(workdir)}
    return subprocess.run(
        [_lint_imports_executable(), "--config", str(workdir / ".importlinter")],
        cwd=workdir,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cross_layer_import_is_rejected(tmp_path: Path) -> None:
    """core 反向 import hands 必须被分层契约拦下，并报出契约名。"""
    workdir = _build_fixture(tmp_path, f"import {FIXTURE_PACKAGE}.hands\n")
    result = _run_contract(workdir)
    assert result.returncode != 0
    assert "器官分层单向依赖" in result.stdout


def test_clean_fixture_passes(tmp_path: Path) -> None:
    """同一条契约在合规代码上必须放行，否则说明配置本身写错了。"""
    workdir = _build_fixture(tmp_path, "")
    result = _run_contract(workdir)
    assert result.returncode == 0, result.stdout


def test_importing_roles_is_rejected(tmp_path: Path) -> None:
    """任何模块 import 角色卡数据都要被单独的 forbidden 契约拦下。"""
    workdir = _build_fixture(tmp_path, f"import {FIXTURE_PACKAGE}.roles\n")
    result = _run_contract(workdir)
    assert result.returncode != 0
    assert "角色卡只读数据" in result.stdout
