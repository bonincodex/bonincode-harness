# MIGRATION — 两原包 → BCH 映射

迁移原则：**保留设计、重写文本、丢弃宣称**。所有 BCH 产物均为重新撰写；原包脚本不运行、不复制。审计依据：bonincode-skills 60 技能（保留 17 / 重写 33 / 丢弃合并 10，安全 12 条）；BLE（保留 10 / 重写 12 / 丢弃 10，安全 18 条）。

## 1. bonincode-skills → BCH

### 1.1 保留（精选重写进 BCH 技能层）

| 原技能 | BCH 去向 | 保留的设计 |
|---|---|---|
| verification | [skills/verification](skills/verification/SKILL.md) | 证据优先的完成定义 |
| ai-self-verification | [skills/ai-self-verification](skills/ai-self-verification/SKILL.md) | 失败模式分类 + 机器证据 verdict |
| qa-gate | [skills/qa-gate](skills/qa-gate/SKILL.md) | 量化门禁、BLOCK verdict、关键 20% 清单 |
| source-driven-development | [skills/source-driven-development](skills/source-driven-development/SKILL.md) | 官方文档 grounding + 引用 |
| idea-refine | [skills/idea-refine](skills/idea-refine/SKILL.md) | 发散/收敛流程 |
| ddce-engine | [skills/ddce](skills/ddce/SKILL.md) | 分层推理，改为按风险分级触发 |
| using-skills | [skills/using-skills](skills/using-skills/SKILL.md) | 路由 + precedence（降格为建议） |
| parallel-agents | [skills/parallel-agents](skills/parallel-agents/SKILL.md) | 成本预算治理、收益递减停止 |
| context-engineering | [skills/context-engineering](skills/context-engineering/SKILL.md) | 上下文分层、外部内容信任等级 |
| code-review | [skills/code-review](skills/code-review/SKILL.md) | 五轴审查、严重度分级 |
| shipping-and-launch | [skills/shipping-and-launch](skills/shipping-and-launch/SKILL.md) | GO/NO-GO、强制回滚、小变更豁免 |
| data-migration-safety | [skills/data-migration-safety](skills/data-migration-safety/SKILL.md) | expand-migrate-contract、可逆性分析 |
| supply-chain-security | [skills/supply-chain-security](skills/supply-chain-security/SKILL.md) | SBOM/SLSA 思路、不自动加依赖 |
| accessibility-engineering | [skills/accessibility](skills/accessibility/SKILL.md) | WCAG 2.2 AA 检查法 |
| skill-telemetry | [skills/skill-telemetry](skills/skill-telemetry/SKILL.md) | prevented/missed 度量 + 隐私白名单 |

未单独成技能的保留项：test-harness-engineering 并入 qa-gate 的测试分层；compliance-governance 按项目裁剪、不进通用包（需要时以项目技能形式按 [writing-skills](skills/writing-skills/SKILL.md) 新写）；templates 的 MIGRATION_PLAN / REQUIREMENT_REGISTRY 思想并入 [templates/STATE.md](templates/STATE.md) 与 spec-and-registry；orchestration-patterns 的三层分工并入 [ARCHITECTURE.md](ARCHITECTURE.md) §4；/ship fan-out 并入 [E2E-WORKFLOW.md](E2E-WORKFLOW.md) 阶段 6。

### 1.2 重写合并（33 个 → 6 个 BCH 技能 + 治理文档）

| 原组 | BCH 去向 |
|---|---|
| security-and-hardening + security-blindspot + security-checklist + security-auditor（四合一） | [skills/security-hardening](skills/security-hardening/SKILL.md) |
| requirements-spec + requirement-registry + spec-driven-development（三合一） | [skills/spec-and-registry](skills/spec-and-registry/SKILL.md) |
| architecture-design + arch-guard | [skills/architecture-design](skills/architecture-design/SKILL.md) |
| implementation + incremental-implementation + test-driven-development | [skills/incremental-implementation](skills/incremental-implementation/SKILL.md) |
| design-discipline + future-proof-design + entropy-guard | 并入 [skills/ddce](skills/ddce/SKILL.md) 的分级协议 |
| writing-skills | [skills/writing-skills](skills/writing-skills/SKILL.md)（加 registry 一致性要求） |
| 其余单项（delivery-governance、product-vision、planning-and-task-breakdown、antipattern-detector、api-and-interface-design、browser-testing、code-simplification、documentation、frontend-ui、performance、ci-cd、deprecation、finishing-branch、git-workflow、git-worktrees、receiving-review、systematic-debugging 等） | 不单独成技能：批准门要求并入 [GOVERNANCE.md](GOVERNANCE.md)，流程要求并入 [E2E-WORKFLOW.md](E2E-WORKFLOW.md)，调试熔断并入 [skills/loop-engineering](skills/loop-engineering/SKILL.md)；项目需要时按 writing-skills 新写 |

非技能资产重写：hooks 三件套（session 全量注入、SDD cache、simplify-ignore）**不移植**——其风险（常驻注入面、缓存投毒、藏匿代码）大于收益，替代方案是按需加载技能 + 带 TTL/来源校验的引用（见 source-driven-development）；install 脚本不移植，BCH v0.1.0 无安装渠道。

### 1.3 丢弃 / 合并消失（10）

test-plan-tdd（已废弃占位）、task-decompose、subagent-dev、brainstorm、context-archive、context-restore、executing-plans、release-manager（技能）、observability、tech-strategy——或为重复薄版，或职责已并入上表。非技能丢弃：失效自审计报告、误提交的安装脚本副本、伪 symlink、多份规则镜像、双语逐节镜像维护方式、过时 hook 文档。

## 2. BLE → BCH

### 2.1 保留（设计思想，机制重写）

| BLE 设计 | BCH 去向 |
|---|---|
| Prove red-first | [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md) §3 |
| Maker-checker + script/judge/human 三级 gate | LOOP-PROTOCOL §4；[agents/checker.md](agents/checker.md)、[agents/judge.md](agents/judge.md) |
| 四维预算 + warnFraction + stall signature | LOOP-PROTOCOL §5 |
| STATE memory spine + 三层记忆 | [templates/STATE.md](templates/STATE.md)；ARCHITECTURE §4.3 |
| Lessons ≥2 次晋升 | [RSI.md](RSI.md) §2；[agents/librarian.md](agents/librarian.md) |
| Pattern 治理元数据（level/cadence/cost/denylistTouched/autoMerge/humanGate） | [patterns/](patterns/feature-loop.md) + [registry.json](registry.json) |
| Acceptance 每条绑定 gate 类型 | [templates/ACCEPTANCE.md](templates/ACCEPTANCE.md) |
| Human signoff 三态 | GOVERNANCE §1（改为批准记录独立于 agent 可写文件） |
| Loop readiness audit 清单思路 | [skills/loop-engineering](skills/loop-engineering/SKILL.md) 启动检查 |
| Mock sub-agent 集成测试思路 | E2E-WORKFLOW 裁剪二；参考实现测试要求 |

### 2.2 重写（引擎与角色）

BLE 引擎（verify-loop / budget / state / cli / adapters / run-chain / judge / audit / cost）不移植代码：由 `reference/` 零依赖 Python 参考实现按 LOOP-PROTOCOL 重新实现，修复审计指出的首轮 prompt 缺失败样本、false-green、预算估算冒充计量、kill marker 不被读、human gate 可伪造、路径穿越、shell 注入等问题。BLE 的 8 agents / 16 skills 合并去重后重写为 BCH 的 8 角色（[agents/](agents/director.md)）与 loop-engineering 技能；10 patterns 收敛为 6 个（feature / bugfix / review / research / release / rsi），全部 `autoMerge=false` 且带 humanGate，消除原包口径冲突。

### 2.3 丢弃（10）

三份 PRD 重复副本与 PRD_Progress、20 篇双语镜像手册、虚构案例冒充真实证据的 stories、自评高分的 audit_review、运行日志与 mock 残留、随包分发的 node_modules/dist、junction 全局安装脚本、无 frontmatter 的重复 skills、无数据支撑的指标宣称与 badge、与 red-first 冲突的 open-loop starter 现形态。

## 3. 迁移步骤（把既有项目接入 BCH）

1. **盘点**：列出项目现用技能/loop/模板，对照上表标去向；不在表中的按 writing-skills 评估新写或丢弃。
2. **定级**：为项目定默认 rigor 与 denylist 追加条目，写入项目 STATE。
3. **换门**：把既有验收改写为 ACCEPTANCE 格式（每条绑 gate）；把人工批准从可写文件迁到批准记录。
4. **换状态**：STATE 迁到 [templates/STATE.md](templates/STATE.md) 结构；lessons 结构化并开始计数。
5. **验一致**：跑 registry 与文件一致性检查；内部链接校验；回归集建首批用例。
6. **试运行**：先在一个低风险任务上走完整 E2E（或单个 pattern），证据齐全后再扩大；常驻 loop 需单独批准 cadence 与预算。

## 4. 不迁移的东西

原包的安装脚本、hooks、镜像文档、指标宣称、个人路径与邮箱等残留一律不带入。BCH 与原包无运行时依赖；原包归档与否由用户另行决定，BCH 不对其做任何删除或修改。
