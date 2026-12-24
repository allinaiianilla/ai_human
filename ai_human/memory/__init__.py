"""memory —— 记忆

这是什么：四类记忆（自传 / 情节 / 事实 / 便签）的写入与检索
属于哪层：memory（器官层，与 brain / ledger / hands / interfaces 平级）
允许依赖：core；不反向依赖 ledger
对外暴露：骨架阶段为空；S6 起导出各类记忆的写入与检索
刻意不做：不判断该不该记（写入时机由复盘编排决定），不做向量检索
"""

__all__: list[str] = []
