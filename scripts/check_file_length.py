"""check_file_length —— 单文件行数守卫

这是什么：扫描源码目录下的 Python 文件，超过硬上限即失败并列出超限文件
属于哪层：仓库工具（scripts/），不进 ai_human 包的导入图
允许依赖：标准库
对外暴露：main(argv) -> int，0 通过、1 有超限文件
刻意不做：不改文件、不给拆分建议、不检查行数以外的规范
"""

from __future__ import annotations

import sys
from collections.abc import Iterator, Sequence
from pathlib import Path

MAX_FILE_LINES = 400  # CONVENTIONS 第 3 节：目标 ≤ 300 行，硬上限 400 行
DEFAULT_SCAN_ROOTS = ("ai_human", "scripts", "tests")
SKIPPED_DIR_NAMES = frozenset(
    {".git", ".venv", "venv", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache"}
)


def count_lines(path: Path) -> int:
    """返回文件行数：按换行符切分，末尾没有换行也算一行。"""
    return len(path.read_text(encoding="utf-8").splitlines())


def iter_python_files(roots: Sequence[Path]) -> Iterator[Path]:
    """递归产出 roots 下的 Python 文件；roots 里直接给到的文件原样收录。"""
    for root in roots:
        if root.is_file():
            yield root
            continue
        for path in sorted(root.rglob("*.py")):
            if SKIPPED_DIR_NAMES.isdisjoint(path.parts):
                yield path


def find_violations(paths: Sequence[Path]) -> list[tuple[Path, int]]:
    """返回超过硬上限的 (文件, 行数)，顺序沿用目录遍历顺序。"""
    violations: list[tuple[Path, int]] = []
    for path in iter_python_files(paths):
        lines = count_lines(path)
        if lines > MAX_FILE_LINES:
            violations.append((path, lines))
    return violations


def main(argv: Sequence[str] | None = None) -> int:
    """检查命令行给出的目录或文件（缺省为三个源码目录），有超限返回 1。"""
    args = list(sys.argv[1:] if argv is None else argv)
    roots = [Path(arg) for arg in args] if args else [Path(root) for root in DEFAULT_SCAN_ROOTS]
    violations = find_violations(roots)
    if violations:
        for path, lines in violations:
            print(
                f"{path}: {lines} 行，超过硬上限 {MAX_FILE_LINES} 行，请按职责拆分",
                file=sys.stderr,
            )
        print(f"文件长度检查失败：{len(violations)} 个文件超限", file=sys.stderr)
        return 1
    print(f"文件长度检查通过：均未超过 {MAX_FILE_LINES} 行")
    return 0


if __name__ == "__main__":
    sys.exit(main())
