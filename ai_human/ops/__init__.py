"""ops —— 治理面

这是什么：给人用的入口：CLI、日记、成本报表、复盘、提案、急停
属于哪层：ops（位于器官层之上、组装根之下）
允许依赖：core；brain / ledger / memory 的公开接口；能力目录由 app.py 注入
对外暴露：骨架阶段为空；S1 起导出 halt/resume 与 CLI 子命令
刻意不做：不 import hands 与 interfaces 的实现，不被任何器官层 import
"""

__all__: list[str] = []
