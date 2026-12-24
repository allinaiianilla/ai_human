"""scripts —— 仓库守卫脚本

这是什么：不属于运行时任何一层的检查脚本，只在本地与 CI 里跑
属于哪层：仓库工具，不参与 ai_human 包的导入图
允许依赖：标准库
对外暴露：无（按文件名直接执行，例如 scripts/check_file_length.py）
刻意不做：不放进 ai_human 包，也不被 ai_human 的任何模块 import
"""

__all__: list[str] = []
