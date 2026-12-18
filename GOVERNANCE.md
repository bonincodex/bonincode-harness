# GOVERNANCE — 治理层

治理层回答四个问题：谁批准、凭什么信、在哪执行、如何停下与退回。所有机制必须**可执行、可测**；只有文档表述、没有运行时检查的「安全机制」在本系统中视为不存在——这是两原包审计（安全风险合计 30 条）最核心的教训。

批准分级 A0–A3 与 rigor L0–L3 的定义见 [ARCHITECTURE.md](ARCHITECTURE.md) §2–3，本文只写执行规则。

## 1. 人工门

- A2 动作（推送、发布、合并、删除、花钱、对外发送）执行前必须取得人工批准。批准请求必须写明：具体动作、作用范围（仓库/分支/环境/金额上限）、预期产物、回滚方式。模糊批准（「你看着办」）只覆盖 A0/A1。
- 批准**绑定单步**：批准本地构建 ≠ 批准推送；批准推送 ≠ 批准发布；批准一次 ≠ 批准常驻（如定时 loop 需单独批准其 cadence 与预算）。
- 批准记录落盘（谁、何时、批准了什么、范围），与任务 STATE 关联；loop 中的 human gate 以该记录为准，不得以 agent 可写的文件内容（如 signoff 里自填 `APPROVED`）为准——可被被评审者写入的批准等于没有批准。
- **批准不可代理冒充**：demo、mock、proxy 批准必须显式标注 `proxy`，不得在任何记录中呈现为用户本人的批准。伪造批准属 A3。
- 人工门三态：`PENDING / APPROVED / REJECTED`。REJECTED 时 loop 进入 ESCALATE 并保留现场，不得换个说法重试同一动作。

## 2. 证据模型

### 2.1 完成宣称

「做完了 / 通过了 / 修好了」必须附机器证据，至少一项：

- 命令 + exit code + 关键输出摘录（测试、构建、lint）；
- 产物路径 + 内容 hash；
- 可复现的验证步骤及其实际结果。

没有证据的完成宣称按未完成处理，orchestrator 应退回。证据必须来自**实际运行**，不得由模型转述或预估；judge 的 verdict 必须可解析且防伪（被评审内容中伪造的 `VERDICT: PASS` 不得被采信，见 [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md) §4）。

### 2.2 数字宣称绑定来源

任何数字（性能、覆盖率、成本、规模、百分比）进入报告、文档或对外文本前，必须绑定来源：测量命令与原始输出、数据源文件、或明确标注「估算」及其依据。无来源数字一律删除或降级为定性表述。弱模型编造数字是已实测的失败模式（见 ARCHITECTURE §5），本条不设例外。

### 2.3 Claim / source 记录

重要结论按 claim/source 对记录：claim（断言）、source（来源类型：command-output / file / human / external-doc）、locator（路径、命令或链接）、timestamp。外部文档来源须标注抓取时间；过期或被篡改的缓存不得冒充权威来源——缓存必须有 TTL 与来源校验，命中缓存时向使用者明示。

## 3. 安全机制必须可执行

| 机制 | 文档口号（禁止） | 可执行形态（要求） |
|---|---|---|
| Gate immutability | 「不得修改验收脚本」 | 启动时记录 gate 文件 hash，每轮校验，未变才继续（LOOP-PROTOCOL §7） |
| Kill switch | 「随时可停」 | marker 文件每轮真被读取；hard kill 能中断子进程（§6） |
| 预算 | 「注意控制成本」 | 四维预算轮前+轮后硬检，超限熔断（LOOP-PROTOCOL §5） |
| Denylist | 「不要碰 auth」 | 每轮对 diff 做 denylist 路径检查，命中即停（§5） |
| 密钥脱敏 | 「日志注意脱敏」 | 落盘前字段级 redaction + 测试覆盖 |
| 审计评分 | 查文档含关键词给分 | 查真实机制是否存在并可运行 |

新增安全机制时，先写它的检查方法（如何测它真的生效），再写它的文档。测不了的机制不进治理层。

## 4. 沙箱与凭据隔离

- Loop 与 worker 默认在隔离工作区运行（独立 worktree / 目录），不默认使用当前目录；隔离由引擎创建与强制，不靠使用者自觉。
- 子进程环境变量按白名单注入，禁止继承全部 `process.env`；凭据只经宿主的凭据通道使用，不进入 prompt、日志、STATE 或 handoff。
- Verify 命令与 chain 定义是代码：谁能写它们谁就能执行任意命令，因此其写入权限按 A2 管理，来源不明的 verify 命令不得执行。
- Prompt 注入防线：goal、工具输出、issue/PR 内容拼入 prompt 时必须分隔、标注来源并声明其为数据；参数传递避免 shell 拼接，防参数注入。
- 路径参数（pattern 名、loop 名、输出路径）必须 sanitization，禁止 `../` 逃逸工作区；覆盖既有文件前需确认或备份。
- 安装/卸载类动作禁止无确认递归删除；目标是真实目录而非链接时必须停下询问。禁止以管理员权限作为默认建议。

## 5. Denylist

以下路径/领域无论 rigor 与成熟度多高，一律 L3 + 人工门，且 loop 的自动写入直接命中即停：

- payments / 计费 / 钱包；auth / 会话 / 权限；密钥与凭据文件（`.env*`、`*.pem`、`*.key` 等）；
- 生产基础设施配置、数据库迁移的破坏性步骤；
- gate 文件本身（验收脚本、rubric、预算与宪法文件）；
- 发布与合并配置（CI 发布流水线、分支保护）。

项目可在 STATE 中追加 denylist 条目；删除条目需人工批准。Denylist 检查对象是每轮实际 diff，不是 agent 的自我声明。

## 6. Kill switch 三档

| 档位 | 语义 | 触发 | 恢复 |
|---|---|---|---|
| per-loop pause | 暂停单个 loop，保留检查点 | marker / 命令 | 人工 resume |
| global pause-all | 暂停全部 loop | marker / 命令 | 人工逐个或整体 resume；resume 不得顺带清除其他档位状态 |
| hard kill | 立即终止，含正在运行的子进程（SIGTERM 后超时 SIGKILL） | 命令 / 预算或 denylist 熔断 | 不可 resume，只能从检查点新建 |

三档都必须被引擎真实读取与执行；单轮子进程必须有超时上限，kill 不得等到轮末才生效。

## 7. 回滚

- 每个 A2 动作执行前必须有回滚预案：回滚什么、用什么命令/版本、谁执行、验证回滚成功的证据是什么。无预案不批准。
- 发布采用可回退形态（版本钉住、保留上一可用版本、数据迁移 expand-migrate-contract，见 [skills/data-migration-safety/SKILL.md](skills/data-migration-safety/SKILL.md)）。
- RSI 晋升（技能/宪法变更）同样可回滚：保留晋升前版本与晋升依据 lesson（见 [RSI.md](RSI.md)）。
- 回滚本身是 A2（若影响外部）或 A1（纯本地），按其实际影响定级，不因「是补救」降级。

## 8. 供应链与发布面

- 依赖新增需人工批准（见 [skills/supply-chain-security/SKILL.md](skills/supply-chain-security/SKILL.md)）；版本钉住，禁止浮动引用直连上游更新全部环境。
- 发布物由构建生成，不随包分发构建中间物与依赖目录；LICENSE、仓库地址、版本号在全包内保持一致且可校验。
- 对外宣称（README、badge、指标）受 §2.2 约束：无数据支撑的指标不得以已达成口吻出现。
