"""interfaces —— 对外通道

这是什么：内外翻译层：把外部消息翻成内部事件，把内部消息翻成外部投递
属于哪层：interfaces（器官层，与 brain / ledger / memory / hands 平级）
允许依赖：core 的事件契约；禁止 brain、hands、ledger
对外暴露：骨架阶段为空；S9 起导出各通道的收发适配器
刻意不做：不做业务判断（要不要回、回什么属于 brain 与 ledger）
"""

__all__: list[str] = []
