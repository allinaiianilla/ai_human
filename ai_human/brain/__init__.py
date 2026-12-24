"""brain —— 大脑

这是什么：只在深想与复盘时通电的思考器官：模型适配、上下文拼装、提示词、成本账、闸门
属于哪层：brain（器官层，与 ledger / memory / hands / interfaces 平级）
允许依赖：core 的 ports、contracts 与配置对象；不 import 数据库与 store
对外暴露：骨架阶段为空；S3 起导出 ThinkerPort 实现与闸门纯函数
刻意不做：不读写数据库，不做状态迁移，不直接发起对外发送
"""

__all__: list[str] = []
