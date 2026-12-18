# E2E-WORKFLOW — 端到端八阶段

从需求到复盘的完整交付流水线。每阶段有明确输入、产物、门、角色与技能映射；阶段门未过不得进入下一阶段（rigor L0/L1 可按 [ARCHITECTURE.md](ARCHITECTURE.md) §2 合并阶段，但不得跳过证据与批准）。示例见 [examples/e2e-example.md](examples/e2e-example.md)。

## 阶段总览

| # | 阶段 | 产物 | 门 | 主角色 | 主要技能 |
|---|---|---|---|---|---|
| 1 | 需求 | PRD + requirement registry | 人工确认范围 | director | [idea-refine](skills/idea-refine/SKILL.md)、[spec-and-registry](skills/spec-and-registry/SKILL.md) |
| 2 | 架构 | ADR + invariants | judge/人工评审 | architect | [architecture-design](skills/architecture-design/SKILL.md)、[ddce](skills/ddce/SKILL.md) |
| 3 | 分解 | task graph + acceptance | 验收可绑定 gate | director + architect | [spec-and-registry](skills/spec-and-registry/SKILL.md)、[loop-engineering](skills/loop-engineering/SKILL.md) |
| 4 | 并行实现 | 代码 + handoff | 每任务 script gate | implementer ×N | [incremental-implementation](skills/incremental-implementation/SKILL.md)、[parallel-agents](skills/parallel-agents/SKILL.md)、[context-engineering](skills/context-engineering/SKILL.md) |
| 5 | 验证 | 证据包（测试/QA 报告） | qa-gate | checker | [verification](skills/verification/SKILL.md)、[ai-self-verification](skills/ai-self-verification/SKILL.md)、[qa-gate](skills/qa-gate/SKILL.md) |
| 6 | 评审 | 评审结论 GO/NO-GO 建议 | judge 裁决 | judge + security-reviewer | [code-review](skills/code-review/SKILL.md)、[security-hardening](skills/security-hardening/SKILL.md) |
| 7 | 发布 | 发布记录 + 回滚预案 | **人工批准（A2）** | release-manager | [shipping-and-launch](skills/shipping-and-launch/SKILL.md)、[supply-chain-security](skills/supply-chain-security/SKILL.md) |
| 8 | 复盘 | lessons + 晋升提案 | librarian 计数 | librarian | [skill-telemetry](skills/skill-telemetry/SKILL.md)、[writing-skills](skills/writing-skills/SKILL.md) |

角色定义见 [agents/](agents/director.md)；模板见 [templates/](templates/PRD.md)；loop pattern 见 [patterns/](patterns/feature-loop.md)。

## 各阶段细则

### 1. 需求（intake + registry）
- 输入：用户意图、约束（预算/期限/禁区）、既有 registry 与 invariants。
- 动作：发散/收敛澄清（idea-refine），把需求写成 PRD（[templates/PRD.md](templates/PRD.md)）并登记 requirement registry；每条需求有 id、验收口径、优先级。
- 门：范围与非目标经人工确认；无验收口径的需求不进 registry。

### 2. 架构（ADR + invariants）
- 输入：PRD、registry、技术约束。
- 动作：关键决策写 ADR（[templates/ADR.md](templates/ADR.md)）；不可变约束（invariants）落盘并纳入后续 diff 检查；高风险决策走 ddce 分级推理。
- 门：ADR 经 architect 自检 + judge 或人工评审；invariants 与 denylist 对齐。

### 3. 分解（task graph + acceptance）
- 输入：PRD、ADR、invariants。
- 动作：拆成可并行任务图（依赖、隔离边界、预算分配）；每任务写 acceptance（[templates/ACCEPTANCE.md](templates/ACCEPTANCE.md)），每条绑定 script/judge/human gate。
- 门：无 acceptance 或 gate 不可判定的任务不得派发；并行预算总额经批准（A2 若涉及花钱）。

### 4. 并行实现（隔离 + handoff 契约）
- 输入：任务包（任务、acceptance、最小上下文、约束）。
- 动作：implementer 在隔离 worktree/目录增量实现（切片 + TDD）；worker 间不互调；完成交 [templates/HANDOFF.md](templates/HANDOFF.md)（产物 hash + 证据）。
- 门：每任务 script gate 绿；handoff 缺证据退回。自动迭代时用 [patterns/feature-loop.md](patterns/feature-loop.md) / [patterns/bugfix-loop.md](patterns/bugfix-loop.md) 并遵循 [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md)。

### 5. 验证（red-first + qa-gate + 证据）
- 输入：产物、acceptance、证据包要求。
- 动作：checker 独立验证：先证明 gate 能红（red-first），再跑全量验证；qa-gate 量化门（覆盖/mutation/flaky 策略按项目声明）；完成宣称逐条绑证据。
- 门：qa-gate PASS 或 BLOCK；BLOCK 回阶段 4，不得带病进评审。

### 6. 评审（多 persona fan-out + judge）
- 输入：diff、证据包、ADR/invariants。
- 动作：code-review 五轴审查；security-reviewer 专审安全面；多 persona 并行独立审查后由 judge 合并裁决（fan-out 预算先批准）。
- 门：judge 给出 GO/NO-GO 建议与必须修复项；NO-GO 回阶段 4/5。

### 7. 发布（GO/NO-GO + 人工批准 + 回滚预案）
- 输入：评审结论、发布清单（[templates/RELEASE-CHECKLIST.md](templates/RELEASE-CHECKLIST.md)）。
- 动作：release-manager 汇总 GO/NO-GO、回滚预案、发布范围；**人工批准后**执行发布；发布后冒烟验证并留证据。
- 门：A2 人工批准 + 回滚预案齐备，缺一不发。小变更豁免条件见 shipping-and-launch，但豁免不豁免批准。

### 8. 复盘（lessons → RSI 晋升）
- 输入：全程 STATE、证据包、失败记录。
- 动作：写结构化 lessons（[templates/LESSON.md](templates/LESSON.md)）；librarian 计数，≥2 次同类提出晋升（[RSI.md](RSI.md)）；telemetry 只记白名单字段。
- 门：lessons 落盘；晋升提案经人工批准后写入并跑回归。

## 裁剪一：大型软件项目

- 全八阶段不合并；阶段 4 按模块/服务切分并行，任务图显式标依赖与接口契约。
- 架构阶段加重：ADR 覆盖数据模型、接口、迁移策略；涉及数据迁移必走 [data-migration-safety](skills/data-migration-safety/SKILL.md)（expand-migrate-contract）。
- 验证阶段加性能与无障碍门（[accessibility](skills/accessibility/SKILL.md) 适用于有 UI 的项目）；发布分批/灰度，回滚预案演练过才算齐备。
- rigor 默认 L2；触 denylist 的子任务单独 L3 + 人工门，不拖慢其余并行线。

## 裁剪二：AI agent 项目

- 需求阶段额外登记：模型能力假设（按实测，无实测按弱模型）、成本上限、失败模式清单（编造数字、假完成、越权动作）。
- 架构阶段额外决策：上下文隔离边界、工具权限面（最小权限）、凭据通道、外部内容信任等级（[context-engineering](skills/context-engineering/SKILL.md)、[source-driven-development](skills/source-driven-development/SKILL.md)）。
- 分解阶段 acceptance 必须包含对抗性用例：prompt injection、gate 伪造、预算击穿、kill 生效——用 script/judge gate 绑定，不靠口头保证。
- 验证阶段用 mock agent / 假工具做集成测试（验证 loop 行为本身），真实模型调用单独预算、单独批准；强模型宣称未实测前 rigor 不降档。
- 发布阶段额外核对：对外宣称与实测证据一致（GOVERNANCE §2.2）；常驻 loop 的 cadence/预算/denylist 经批准后才启用。
