"""hands —— 手脚

这是什么：能力注册表与具体能力实现，按风险等级放行，统一幂等、超时与重试
属于哪层：hands（器官层，与 brain / ledger / memory / interfaces 平级）
允许依赖：core 的 ports 与 contracts；不 import 其他 hands 的能力实现
对外暴露：骨架阶段为空；S4 起导出能力元数据与统一调用入口
刻意不做：不判断业务该做什么，不发对外消息（通道适配器由 app.py 注册进来）
"""

__all__: list[str] = []
