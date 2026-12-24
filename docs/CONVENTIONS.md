# 代码组织与编写规范（v0.1）

> 设计依据：[方案-v0.1.md](./方案-v0.1.md)。本文件回答"怎么把方案写成代码"；先做什么、按什么顺序做，见 [编码计划.md](./编码计划.md)；每一段功能对应哪些文件与函数，见 [功能与代码链路.md](./功能与代码链路.md)。几份文档重叠处只在一处展开，另一处引用。

## 0. 总目标与判断标准

一句话：**一个没参与项目的人（或另一个 AI），拿到一个文件路径，15 分钟内能看懂它做什么、能安全地改它，而且不必读完整个仓库。**

这句话拆成四条可检验的标准，任何设计争议都回到这四条上裁决：

| 标准 | 检验方式 | 常见反例 |
| --- | --- | --- |
| 指向明确 | 只看文件路径就能说出它属于哪一层、负责哪件事 | `utils.py`、`helpers.py`、`agent.py` 这类万能文件 |
| 输入输出明确 | 只看签名和 docstring 就能正确调用，业务含义与代码含义都清楚 | 函数收 `dict` 返回 `dict`，字段靠调用方猜 |
| 可改 | 改这个文件不需要同时改别的文件；跨层改动会被工具拦住 | 改一个渠道参数要动主循环 |
| 可介入 | 不改代码、不重启进程也能查状态、停动作、回放历史 | 只能靠翻日志和读源码判断它在干什么 |

本项目的代码只在"能长期存活、能被外人接手修改"这个前提下评价，不看行数、不看"先进"。

## 1. 目录组织：按器官竖切

按方案的四层架构纵向切分，**不按技术分层**。不建 `models/`、`services/`、`utils/` 这类跨业务的技术壳子，因为它们天然鼓励把不相关的东西塞在一起。

```text
<仓库根>/                       # 仓库根即工作目录，ai_human/ 是唯一的分发单元
├── ai_human/                 # Python 包，import-linter 的 root_package
│   ├── app.py                # 组装根：唯一允许 import 所有分层的文件
│   ├── core/                 # 躯壳：时钟、事件总线、状态库、主循环、看门狗、端口
│   │   ├── clock.py          # 可注入时钟（真实 / fake）
│   │   ├── event_bus.py      # 进程内事件总线
│   │   ├── store.py          # SQLite 连接、迁移、事务、事件落盘
│   │   ├── contracts.py      # 跨层数据契约（Event / WakeContext / Thread / Commitment / Decision）
│   │   ├── ports.py          # 核心需要、由别人实现的接口（Thinker / Ledger / Memory / Toolbox / Cost / Review）
│   │   ├── pipeline.py       # 一次醒来的固定工序：浅睡 → 简报 → 深想 → 执行 → 回填 → 算下次唤醒
│   │   ├── loop.py           # 单进程主循环，只维护 next_wake_at
│   │   └── watchdog.py       # 卡死检测与自重启
│   ├── brain/                # 大脑：模型适配、上下文拼装、提示词、成本账、闸门
│   │   ├── model.py          # 模型适配器与 Thinker 实现，可替换、可 mock
│   │   ├── context.py        # 上下文拼装（我是谁 + 现在几点 + 欠账 + 记忆 + 可用能力）
│   │   ├── prompts.py        # 提示词模板，按角色卡取用
│   │   ├── cost.py           # 成本账与预算视图
│   │   └── gate.py           # 两道闸门规则（纯函数：要不要简报、要不要深想）
│   ├── ledger/               # 台账：线索与承诺
│   │   ├── thread.py         # 线索状态机
│   │   ├── commitment.py     # 承诺、退避、追问上限、审批挂起
│   │   └── wake.py           # compute_next_wake 计算（纯函数）
│   ├── memory/               # 记忆四类：自传 / 情节 / 事实 / 便签
│   │   ├── autobiography.py
│   │   ├── episodic.py
│   │   ├── fact.py
│   │   ├── note.py
│   │   └── retrieve.py
│   ├── hands/                # 手脚：一个能力一个文件
│   │   ├── registry.py       # 能力注册表、放行判断、统一调用（幂等 / 超时 / 重试）
│   │   ├── files.py
│   │   ├── git.py
│   │   ├── test_runner.py
│   │   └── issue.py
│   ├── interfaces/           # 对外通道：飞书、邮件（只做翻译，不做判断）
│   │   ├── feishu.py
│   │   └── email.py
│   ├── roles/                # 角色卡：数据，不是代码（只有包入口，不放逻辑）
│   ├── ops/                  # 治理：日记、成本报表、复盘、提案、急停、CLI
│   │   ├── cli.py
│   │   ├── diary.py
│   │   ├── cost_report.py
│   │   ├── halt.py
│   │   ├── review.py
│   │   └── proposal.py
│   └── config/               # 默认配置；密钥只走环境变量
├── scripts/                  # 仓库守卫脚本，不进 ai_human 的导入图
│   └── check_file_length.py  # 单文件行数硬上限检查
├── tests/                    # 契约测试、core 单测、混沌脚本
│   └── tooling/              # 守卫脚本的自测（契约真的会失败、长度脚本真的会拦）
├── docs/                     # 方案、规范、计划、功能与链路
├── Makefile                  # make check：一次跑完全部检查
├── pyproject.toml            # 依赖、ruff、mypy、import-linter、pytest 配置
├── requirements-dev.txt      # 开发依赖锁文件，钉死版本
└── .pre-commit-config.yaml   # 本地快检，与 CI 同一组命令
```

| 目录 | 一句话职责 | 判断"该不该放这里"的问题 |
| --- | --- | --- |
| `core/` | 躯壳：让进程活着、记得住、叫得醒 | 它是否与"具体干什么活"无关？ |
| `brain/` | 只在深想与复盘时通电的思考器官，含闸门与简报规则 | 它是否只吃上下文、吐决策，不碰数据库？ |
| `ledger/` | 线索、承诺与待批条目：所有"以后要做的事"的唯一账本 | 它是否在维护"谁在等谁、何时再看"？ |
| `memory/` | 四类记忆的写入与检索 | 它是否在解决"下次醒来还记得吗"？ |
| `hands/` | 手脚：能力实现，以及按风险放行的调度器 | 它是否是一个可单独启停的能力？ |
| `interfaces/` | 内外翻译层：外部消息 ↔ 内部事件 | 它是否只做格式与协议转换？ |
| `roles/` | 角色卡：职责、权限、节奏 | 它是数据还是逻辑？是数据才放这里 |
| `ops/` | 给人用的治理面：日记、复盘、提案、急停、CLI | 它是否是"人介入系统"的入口？ |
| `tests/` | 让人敢改的证据 | 它是否只通过公开接口验证行为？ |

**扩展原则：加一个能力 = 在 `hands/` 新增一个文件 + 一行注册。** 核心、大脑、通道都不动。任何"加能力要改主循环"的设计都是错的，必须在评审阶段打回。

## 2. 依赖方向单向

依赖只能从上往下，箭头表示"可以 import"：

```text
app.py（组装根，唯一知道全部分层的地方）
  ├─> ops
  ├─> brain | ledger | memory | hands | interfaces
  └─> core

ops（治理面：复盘、提案、CLI）
  ├─> brain | ledger | memory
  └─> core

brain | ledger | memory | hands | interfaces
  └─> core
      （core 定义端口与契约，不认识上面任何一层）
```

| 模块 | 允许依赖 | 明确禁止 |
| --- | --- | --- |
| `core` | 标准库、基础设施库（asyncio、sqlite3、structlog、pydantic）；`contracts.py` 里的纯数据结构 | import 任何其他分层；出现业务规则（状态迁移、退避、闸门、审批） |
| `ledger` | `core` | `brain`、`hands`、`interfaces`、`ops` |
| `memory` | `core` | 同上；不得反向依赖 `ledger` |
| `brain` | `core`（`ports`、`contracts`、配置对象） | 任何数据库与 `store`；`ledger`/`memory` 的具体实现 |
| `hands` | `core`（`ports`、`contracts`） | 其他 `hands` 的能力实现；`brain`、`interfaces`、`ops` |
| `interfaces` | `core`（事件契约） | 业务判断；`brain`、`hands`、`ledger` |
| `ops` | `core`；`brain`、`ledger`、`memory` 的公开接口；由 `app.py` 注入的能力目录 | `hands`、`interfaces` 的实现；被任何器官层 import |
| `roles` | 无（纯数据文件） | 被任何模块 import（`app.py` 只按路径读取，不 import 这个包） |
| `app.py` | 全部 | 承载业务判断；它只做组装与注入 |

几条落地解释：

- **core 怎么调大脑**：`core/ports.py` 定义 `ThinkerPort` 协议，`app.py` 把 `brain/model.py` 的实现注入 `core/pipeline.py`。core 只认识协议，不认识实现。
- **core 里的数据契约与业务规则怎么分**：`core/contracts.py` 只放字段与枚举（`Event`、`WakeContext`、`Thread`、`Commitment`、`Decision`），不放任何函数式规则。这样 `brain` 能拿到具名结构而不必 import `ledger`；状态迁移、退避序列、闸门判定、审批判断分别留在 `ledger`、`brain`、`hands/registry.py`。判断标准：删掉 `contracts.py` 里的所有函数，业务行为不应发生变化——因为那里本不该有函数。
- **大脑怎么拿到数据**：`brain` 通过 `core/ports.py` 的 `LedgerPort`、`MemoryPort` 端口取具名结构，端口由 `app.py` 注入；`brain` 不 import 数据库、不认识表结构，也不拼 SQL。
- **通道为什么不能有判断**：`interfaces/` 只回答"这条外部消息翻译成什么事件""这条内部消息怎么发出去"。要不要回、回什么，属于 `brain` 与 `ledger`。对外发送能力由 `app.py` 把 `interfaces` 的 `send_message()` 注册进 `hands/registry.py`，因此 `hands` 不需要 import `interfaces`。
- **ops 为什么单独一层**：复盘要同时读台账、记忆并调用大脑，CLI 要读台账并审批提案。把它放在器官层之上、`app.py` 之下，既满足"人能介入"，又不让器官层反向依赖治理面。`aih hands list` 需要的能力元数据由 `app.py` 注入，`ops` 不直接 import `hands`。

强制执行：用 import-linter 把上表写成契约（分层契约 + 禁止 import `roles` + 禁止 `core` 出现业务模块名），纳入 CI，违反即失败。配置方法见第 11 节。

## 3. 文件规范

1. **一个文件一个概念。** 概念以"器官里的一个部件"为单位，不以"工具"为单位。
2. **行数上限：目标 ≤ 300 行，硬上限 400 行**（由脚本阻断，见第 11 节）。超了按职责拆，不按行数硬切。
3. **文件顶部六行说明**，缺一行即视为不合格：

```python
"""files —— 只读文件能力

这是什么：把 read_text / list_dir 两个动作包装成 Capability
属于哪层：hands（能力实现），一个能力一个文件
允许依赖：core.ports、core.contracts、标准库；不 import 其他 hands
对外暴露：CAPABILITIES（注册表读取的列表）
刻意不做：不写文件、不判权限、不发日志（权限与审计在 hands/registry 与 brain/gate）
"""
```

最后两项是防腐层："对外暴露"限定了别人可以依赖什么，"刻意不做"提前挡住后来者往这个文件里加职责。新增职责请新建文件。

4. **公开接口在模块 `__init__.py` 显式导出**，用 `__all__` 列清楚；其余一律以下划线开头。`__init__.py` 只做导出，不写逻辑。
5. **不允许用延迟 import 掩盖依赖方向错误。** 出现循环 import，说明分层错了，改设计，不打补丁。

## 4. 函数规范

- **类型注解齐全**，`mypy --strict` 通过，不滥用 `Any`。
- **纯函数优先。** 能用"输入 → 输出"表达的（如 `compute_next_wake`、退避序列、闸门判断）必须写成纯函数，副作用留在边界。
- **docstring 写业务语义**：它替业务做什么、前置条件、副作用、失败时抛什么。不复述类型（类型注解已经说了）。
- **有副作用就用动词前缀**：`send_` / `write_` / `delete_` / `fetch_` / `schedule_` / `cancel_`。只做计算的用名词化动词（`compute_next_wake`）或直接动词。
- **一屏之内**（约 40 行）。超了就说明它在做不止一件事。
- **参数超过 4~5 个就收进数据结构**，通常是本模块的 dataclass，不要用 `**kwargs` 糊过去。
- **错误显式**：每层定义自己的异常基类（`core.errors.CoreError`、`hands.errors.CapabilityError`、`interfaces.errors.DeliveryError`），只捕获自己认识的异常，其余继续上抛。
- **不吞异常。** 能力失败不是崩溃，而是回填一个失败事件并记账（见方案"手脚失败只回填事件"）；但"回填"必须发生在明确知道失败原因之后。

```python
# 反例：既吞了异常，又没告诉任何人发生了什么
try:
    subprocess.run(["git", "push"], timeout=30)
except Exception:
    pass

# 正例：超时、非零退出、网络错误分开处理，统一转成能力失败事件
result = run_git(["push"], timeout=PUSH_TIMEOUT_SECONDS)
if result.timed_out:
    raise CapabilityError("git push 超过 %ss" % PUSH_TIMEOUT_SECONDS, retryable=True)
```

## 5. 数据契约

- **跨模块禁止裸露 `dict` / `list`。** 一律使用有名字的结构：纯数据用 `@dataclass(frozen=True)`；需要校验的外部输入（配置文件、外部 API 响应、模型输出）用 pydantic 模型。
- **字段必须有说明**，并写清单位与时区。**时间一律 UTC aware**，只在展示层（日记、CLI、对外消息）转本地时区。
- **事件必须带类型名与版本号。** 改字段必须升 `version`，消费方按版本分支，不做"猜字段"。事件外壳定义在 `core/contracts.py`，载荷由所属层定义（如 `ledger/events.py` 的 `CommitmentDue`），避免业务结构沉进 `core`。
- **对外调用统一三件套**：超时、重试（含上限与退避）、幂等键。三者缺一不可，且必须能在契约测试里被断言。

```python
@dataclass(frozen=True)
class Event:
    type: str                      # 例如 "commitment.due"
    version: int                   # 载荷 schema 版本，改字段必须 +1
    event_id: str                  # 去重与幂等依据
    trace_id: str                  # 一次醒来的追踪 id，串起本次所有动作
    occurred_at: datetime          # UTC aware
    payload: EventPayload          # 有名字的结构；具体类型由所属层定义，不是 dict
```

## 6. 配置与常量

- **节奏、上限、模型名、密钥、渠道参数全部外置**：默认值放 `config/`，密钥只从环境变量读，不落盘、不进 git。
- **代码中禁止魔法数字。** 一切阈值写成命名常量，并在注释里写清依据：

```python
WAKE_TICK_SECONDS = 300                  # 浅睡规则 tick 间隔
MAX_PARALLEL_THREADS = 8                 # 并行线索硬上限，防无限自我唤醒
FOLLOWUP_BACKOFF_MINUTES = (5, 10, 20, 40)  # 追问退避序列，与方案一致
```

- **配置在读入时校验一次**，得到一个有类型的配置对象注入各模块。运行期不允许随处 `os.getenv`，否则无法做测试，也无法回答"它现在到底按什么参数跑"。

## 7. 日志与可观测

- **结构化日志**：JSONL，一行一个事件，字段固定（`ts`、`level`、`trace_id`、`module`、`event`、`detail`），便于 `jq` 过滤与后续统计。
- **决策日志必须写"为什么"**，不能只写"做了什么"。最低要求三个字段：看到了什么、排除了什么、为什么选这个。
- **一次醒来一个 `trace_id`**，串起这次醒来的简报、决策、能力调用、花费。回答"它为什么花了 3 块钱"时只查一个 id。
- **两种记录分开**：给机器读的运行记录（JSONL）与给人读的日记（Markdown）分开存放，日记不参与解析，运行记录不追求好读（对应方案"治理"一节）。

## 8. 可介入性（重点）

系统的价值有一半在"人能随时插手"。以下能力不许等到后期才补，最迟在对应阶段交付：

| 诉求 | CLI 命令（示意） | 落地阶段 |
| --- | --- | --- |
| 建一个临时闹钟（存活验收用） | `aih alarm --in 90s` | S1 |
| 急停 / 恢复 | `aih halt` / `aih resume` | S1 |
| 查台账 | `aih ledger list` | S2 |
| 看单条线索的完整来龙去脉 | `aih ledger show <thread_id>` | S2 |
| 手动唤醒一次（不等闹钟） | `aih wake --now [--think]` | S2 |
| 暂停 / 放弃某条承诺 | `aih commitment pause <id>` / `aih commitment cancel <id>` | S2 |
| 回放某次醒来做了什么 | `aih replay <trace_id>` | S3 |
| 今日花费 | `aih cost today` | S3 |
| 列出已注册能力及风险等级 | `aih hands list` | S4 |
| 审批挂起的承诺 | `aih commitment approve <id>` / `aih commitment reject <id>` | S5 |
| 看提案 / 批准 / 拒绝 / 回滚 | `aih proposal list` / `aih proposal approve <id>` / `aih proposal reject <id>` / `aih proposal rollback <id>` | S7 |
| 手动跑一次复盘 | `aih review --now` | S7 |

硬性要求：

- **数据可直接打开**：台账、事件、记忆落 SQLite 与 JSONL，`sqlite3 data/aih.db ".tables"`、`tail -f logs/runtime.jsonl` 就能看，不需要专用工具。
- **急停一键生效**：写一个标记文件即可让主循环在下一个 tick 停下，不改配置、不重启、不等当前任务结束太久。
- **加能力不改核心**：见第 1 节扩展原则。CLI 也应支持列出已注册能力及其风险等级（`aih hands list`）。
- **所有人工干预留痕**：谁在什么时候暂停了哪条承诺，要能在台账与运行记录里查到。

## 9. 测试要求

- **每个能力必须有契约测试**：固定输入输出 schema，跑 dry-run，断言"没有副作用、返回结构符合契约"。新能力不附契约测试不予合并。
- **纯逻辑必须有单元测试**：`compute_next_wake`、退避序列、闸门判断、状态机迁移，覆盖到边界；它们分布在 `ledger`、`brain`、`core`，按所在层测试，不因为"属于核心机制"就都塞进 core。
- **时间必须可注入**：所有涉及时间的逻辑通过 `Clock` 端口取时间，测试用 fake clock 推进，不靠 `sleep` 真等。出现 `time.sleep` 的测试视为不合格。
- **不追覆盖率数字，追"改一个文件还能跑通"**：判断标准是随机关掉某个非核心能力、改动某个模块后，其余测试仍能定位到问题，而不是把覆盖率刷到 90%。
- **测试只走公开接口**，不 import 私有函数，不 mock 到自己人身上（只 mock 外部：模型、网络、子进程）。

## 10. 提交与评审

- **小步提交，一次一个意图。** 一个提交里同时出现"改逻辑 + 调格式 + 改文案"就拆开。
- **提交说明四问**（缺一问即视为不合格）：

```text
改了什么：新增 ledger/wake.py，compute_next_wake 改为纯函数
为什么：原来在 loop 里内联计算，无法单测，且每次改动都碰主循环
怎么验证：pytest tests/ledger/test_wake.py；aih ledger list 观察 next_wake_at
怎么回滚：删除该文件并还原 loop.py 中的内联计算（单提交，git revert 即可）
```

- **PR 模板同样四问**，外加一条"是否引入新的跨层依赖"。评审只盯四件事：指向是否明确、依赖是否越界、契约是否完整、是否可介入。

## 11. 自动化守卫

规范靠工具挡住，不靠自觉。以下检查接入 pre-commit（本地快检）与 CI（全量），任一失败不可合并：

| 检查 | 工具 / 做法 | 失败示例 |
| --- | --- | --- |
| 格式化与 lint | `ruff format` + `ruff check` | 未使用 import、可变默认参数 |
| 严格类型 | `mypy --strict` | 返回值缺注解 |
| 依赖方向 | `import-linter` 分层契约 | `core/loop.py` import `hands.git` |
| 文件长度 | `scripts/check_file_length.py` 扫描，> 400 行失败 | 单个文件 620 行 |
| docstring | `ruff` 的 D 规则（选必要子集） | 公开函数无说明、模块缺六行头 |
| 测试 | `pytest`，含契约测试 | 能力无 dry-run 断言 |

`import-linter` 契约要点（与第 2 节表格一一对应），实际配置在仓库根的 `pyproject.toml`：

```toml
[tool.importlinter]
root_packages = ["ai_human"]

[[tool.importlinter.contracts]]
name = "器官分层单向依赖"
type = "layers"
layers = [
    "ai_human.app",
    "ai_human.ops",
    "ai_human.brain | ai_human.ledger | ai_human.memory | ai_human.hands | ai_human.interfaces",
    "ai_human.core",
]

[[tool.importlinter.contracts]]
name = "角色卡只读数据，禁止被 import"
type = "forbidden"
source_modules = ["ai_human"]
forbidden_modules = ["ai_human.roles"]
```

第二条 `forbidden` 契约对应"任何模块不得 import `ai_human.roles`"：角色卡只由 `app.py` 按路径读数据。

以上检查统一由仓库根的 `make check` 驱动（`ruff format --check` → `ruff check` → `mypy` → `lint-imports` → 文件长度 → `pytest`），CI 直接跑 `make check`，pre-commit 钩子用同一组命令。契约本身也要有测试：`tests/tooling/` 里用故意违规的 fixture 证明 linter 真的会失败，避免"配置写错却静默通过"。

## 12. 语言约定与术语表

- **标识符一律英文**；**注释、文档、日记、日志、CLI 输出一律中文**。变量名不许中英混拼。
- **注释只解释"为什么"**，不解释"是什么"（是什么交给命名和 docstring）。禁止 `# 循环遍历列表` 这类注释。
- **术语只用一个说法**，代码标识符与中文词固定对应，改动术语要全仓同步：

| 中文 | 代码标识符 | 含义 |
| --- | --- | --- |
| 躯壳 | `core` | 不依赖具体岗位的运行时 |
| 唤醒 | `wake` | 从睡眠到处理一次到期点的完整过程，带唯一 `trace_id` |
| 大脑 / 深想 | `brain` / `deep_think` | 大模型出场的思考环节 |
| 浅睡 / 定向简报 / 深想 | `shallow_sleep` / `briefing` / `deep_think` | 三级睡眠 |
| 闸门 | `gate` | 决定"这次要不要动用大脑"的规则 |
| 线索 | `thread` | 一件正在跟进的事 |
| 承诺 | `commitment` | 对某人/某事的到期约定 |
| 唤醒时刻 | `next_wake_at` | 下次醒来的唯一业务依据 |
| 追问 / 退避 / 升级 | `follow_up` / `backoff` / `escalate` | 等待期的跟进机制 |
| 回填 | `writeback` | 执行结果写回台账与事件，失败也回填 |
| 能力 / 手脚 | `capability` / `hands` | 可注册的具体动作 |
| 风险等级 | `risk_level` | 只读 / 可逆写 / 不可逆或对外 |
| 待批 | `approval` | 不可逆或对外动作挂起后生成的审批条目 |
| 角色卡 | `role_card` | 岗位的数据描述 |
| 预算 | `budget` | 日预算、单次上限、复盘保留额 |
| 禁发时段 | `quiet_hours` | 不对外发送的时间窗 |
| 急停 | `halt` | 一键停止一切主动行为 |
| 复盘 / 每日沉淀 | `review` / `daily_digest` | 事实 / 判断 / 改变三层总结 |
| 改进提案 | `proposal` | 复盘产出、须人工批准才生效的改动建议 |
