# ai_human 的检查入口：make check 一次跑完全部守卫（与 CI 完全一致）。
# 优先使用仓库内 .venv，没有虚拟环境时退回 PATH 上的 python3。
VENV := .venv

ifeq ($(wildcard $(VENV)/bin/python),)
BIN := $(shell dirname $$(command -v python3))
else
BIN := $(VENV)/bin
endif

PYTHON := $(BIN)/python
RUFF := $(BIN)/ruff
MYPY := $(BIN)/mypy
PYTEST := $(BIN)/pytest
LINT_IMPORTS := $(BIN)/lint-imports
PRE_COMMIT := $(BIN)/pre-commit

PIP_INDEX_URL ?= https://pypi.org/simple

.PHONY: help install check format lint types deps filesize test hooks

help:
	@echo "make install  —— 建 .venv 并按锁文件安装开发依赖"
	@echo "make check    —— 格式 + lint + 类型 + 依赖方向 + 文件长度 + 测试"
	@echo "make hooks    —— 用 pre-commit 跑一遍全部钩子"

install:
	python3 -m venv $(VENV)
	$(PYTHON) -m pip install --index-url $(PIP_INDEX_URL) --upgrade pip
	$(PYTHON) -m pip install --index-url $(PIP_INDEX_URL) -r requirements-dev.txt

check: format lint types deps filesize test
	@echo "make check：全部检查通过"

format:
	$(RUFF) format --check .

lint:
	$(RUFF) check .

types:
	$(MYPY)

deps:
	$(LINT_IMPORTS) pyproject.toml

filesize:
	$(PYTHON) scripts/check_file_length.py

test:
	$(PYTEST)

hooks:
	$(PRE_COMMIT) run --all-files
