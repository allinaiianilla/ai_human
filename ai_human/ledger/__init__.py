"""ledger —— 台账

这是什么：线索与承诺：所有"以后要做的事"的唯一账本，含退避、追问上限与审批挂起
属于哪层：ledger（器官层，与 brain / memory / hands / interfaces 平级）
允许依赖：core；禁止 brain、hands、interfaces、ops
对外暴露：骨架阶段为空；S2 起导出线索状态机、承诺操作与 compute_next_wake
刻意不做：不调用模型，不执行能力，不负责对外发送
"""

__all__: list[str] = []
