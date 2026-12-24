"""app —— 组装根

这是什么：读配置、建时钟与状态库、把各层实现注入端口、注册能力与事件处理器
属于哪层：组装根，位于分层契约最顶层，唯一允许 import 全部分层的文件
允许依赖：core / brain / ledger / memory / hands / interfaces / ops / config
对外暴露：骨架阶段为空；S1 起暴露 build_app() 与 main()
刻意不做：不承载业务判断，只做组装与注入
"""

__all__: list[str] = []
