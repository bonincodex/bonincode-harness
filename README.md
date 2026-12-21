# Bonin Code Harness (BCH)

[![Featured on AI Agents Directory](https://aiagentsdirectory.com/featured-badge.svg)](https://aiagentsdirectory.com)

**A governance harness for AI coding agents: completion claims need machine
evidence, numeric claims need bound sources, and irreversible actions need
human approval.** One `registry.json` generates the Claude / Gemini / Cursor /
Codex adapters; rigor adapts L0–L3 and approval tiers run A0–A3.

## Try it in a minute

Zero dependencies, Python 3.9+, no network, no API keys:

```bash
git clone https://github.com/bonincodex/bonincode-harness
cd bonincode-harness
python3 reference/demo.py   # red-first loop, kill switch, budget and gate-tamper interception
python3 -m unittest discover -s reference/tests  # 49 tests
python3 -m unittest discover -s tools/tests      # 14 adapter tests
```

Honest limits: the reference implementation is a skeleton, not a production
engine — no real sandbox, token/cost figures in the demo are simulated and
labelled as such, and the demo gate approval is a labelled proxy
(`proxy=True`), never a substitute for a human approving an A2 action.
Skills and agent files are playbooks, not runtime enforcement.

## 一分钟试跑

零依赖、Python 3.9+、不联网、不用 API key：克隆仓库后运行
`python3 reference/demo.py` 即可看到 red-first 循环与 kill switch / 预算 /
gate 篡改三种拦截；两套测试共 63 个。参考实现是骨架而非生产引擎，
demo 中的计量是标注过的模拟值，门批准是标注过的 proxy，不替代真人批准。

> 状态：**v0.2.0，已公开于 GitHub（bonincodex/bonincode-harness），MIT 许可证**。文档中标注「参考实现」的能力以 `reference/` 下的实际代码与测试为准，未标注实现状态的条目一律视为设计规格，不得对外宣称已实现。

一套面向 Bonin Code 的 harness 系统，用于端到端（E2E）交付大型软件与 AI agent 项目。它把两套既有资产——技能包（bonincode-skills，60 个技能）与循环工程包（Bonin Loop Engineering，简称 BLE）——的可用设计合并、重写为一个有治理的系统，而不是把两包拼在一起。

## 定位

BCH = 四层：

| 层 | 内容 | 入口 |
|---|---|---|
| 技能层 | 21 个精选 playbook，按触发条件路由 | [skills/](skills/using-skills/SKILL.md)、[registry.json](registry.json) |
| 循环引擎层 | loop 状态机协议 + 零依赖参考实现 | [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md)、`reference/`（由参考实现构建，见下） |
| 治理层 | 批准分级、证据模型、沙箱、denylist、kill switch、回滚 | [GOVERNANCE.md](GOVERNANCE.md) |
| RSI 自改进层 | lessons 结构化 → 晋升 → 回归验证的闭环 | [RSI.md](RSI.md) |

核心信条只有一句：**完成宣称必须有机器证据，数字宣称必须绑定来源，不可逆动作必须有人工批准。** 其余一切都是这句话的展开。

## English summary

Bonin Code Harness (BCH) v0.2.0 is a publicly released (MIT) harness for end-to-end delivery of large software and AI-agent projects. It merges and rewrites two prior asset packs (a 60-skill playbook pack and a loop-engineering pack) into four layers: skills, a loop engine protocol with a zero-dependency reference implementation, governance (approval tiers A0–A3, evidence model, sandboxing, denylist, kill switch, rollback), and a gated RSI self-improvement loop. Rigor adapts to model capability × task risk (L0–L3); risk always overrides capability. A single `registry.json` is the source of truth for every skill, agent, pattern, and template. Capabilities are only "implemented" where the reference implementation and its tests say so.

## 快速开始

1. 先读 [ARCHITECTURE.md](ARCHITECTURE.md) 理解四层与分级，再读 [GOVERNANCE.md](GOVERNANCE.md) 理解红线。
2. 接到任务时，用 [skills/using-skills/SKILL.md](skills/using-skills/SKILL.md) 路由到对应技能；技能清单以 [registry.json](registry.json) 为唯一事实源，不要维护镜像清单。
3. 按任务风险定 rigor 等级（L0–L3，见 ARCHITECTURE），按动作性质定批准等级（A0–A3，见 GOVERNANCE）。
4. 大型任务走 [E2E-WORKFLOW.md](E2E-WORKFLOW.md) 的八阶段；需要自动迭代时用 [patterns/](patterns/feature-loop.md) 中的 loop pattern，并遵循 [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md)。
5. 每个阶段的产物用 [templates/](templates/PRD.md) 落盘；跨 agent 交接用 [templates/HANDOFF.md](templates/HANDOFF.md) 的契约，不靠转述。
6. 任务结束写 lessons（[templates/LESSON.md](templates/LESSON.md)），进入 [RSI.md](RSI.md) 的晋升流程。

参考实现位于 `reference/`（零依赖 Python，由并行构建的参考实现子任务交付）：它实现 LOOP-PROTOCOL 的状态机、预算熔断、gate hash 校验等可执行机制。在它落地并通过测试之前，本包的引擎层只是协议规格。

## IDE 适配层（由 registry 生成）

各 IDE 的入口文件不是手写镜像，而是由 [registry.json](registry.json) 经零依赖生成器 `tools/generate_adapters.py` 生成的派生视图。每个生成文件都标注 `GENERATED … DO NOT EDIT` 与来源 registry 条目 id（如 `skill:verification`）；**禁止手改生成文件**，改 registry 或源文件后重新生成：

```bash
python3 tools/generate_adapters.py          # 重新生成（幂等：无变化时不写文件）
python3 tools/generate_adapters.py --check  # 只校验是否过期，不写文件（过期退出码 1）
python3 -m unittest discover -s tools/tests # 适配层测试：双向对应、幂等、标记
```

映射（登记在 registry.json 的 `adapters` 段）：

| registry 条目 | 生成物 |
|---|---|
| skills（21） | `.claude/commands/<name>.md`、`.gemini/commands/<name>.toml`、`.cursor/rules/skill-<name>.mdc` |
| patterns（6） | `.claude/commands/loop-<name>.md`、`.gemini/commands/loop-<name>.toml` |
| templates（7） | `.claude/commands/template-<name-lower>.md`、`.gemini/commands/template-<name-lower>.toml` |
| agents（8） | `.claude/agents/<name>.md` |
| registry 根 | `.claude/commands/bch.md`、`.gemini/commands/bch.toml`、`.cursor/rules/bch-overview.mdc`（alwaysApply）、`AGENTS.md`（Codex/通用）、`.claude-plugin/plugin.json` |

生成器只写上述生成位置；生成目录里的过期文件仅当带生成标记时才删除，无标记的外来文件会让生成器报错中止、绝不删除。适配文件只做路由与约束提示（指向源文件、rigor/approval、触发条件、治理元数据），不复制技能正文——正文的唯一事实源仍是 `skills/` 等源文件。

## 目录

```
bonin-code-harness/
├── README.md            # 本文件
├── ARCHITECTURE.md      # 四层架构、rigor/approval 分级、多 agent 协同
├── GOVERNANCE.md        # 人工门、证据模型、沙箱、denylist、kill switch、回滚
├── RSI.md               # 自改进闭环
├── LOOP-PROTOCOL.md     # loop 状态机规格
├── E2E-WORKFLOW.md      # 八阶段端到端流程
├── MIGRATION.md         # 两原包 → BCH 映射
├── CHANGELOG.md
├── registry.json        # 单一事实源：全部 skills/agents/patterns/templates
├── skills/<name>/SKILL.md   # 21 个技能
├── agents/<role>.md         # 8 个角色
├── templates/               # 7 个模板
├── patterns/                # 6 个 loop pattern 定义
├── reference/               # 参考实现（并行构建，见上）
├── tools/generate_adapters.py  # IDE 适配层生成器（零依赖，见上节）
├── tools/tests/             # 适配层测试
├── .claude/ .gemini/ .cursor/ .claude-plugin/ AGENTS.md  # 生成的 IDE 适配层（勿手改）
└── examples/e2e-example.md  # 一个走通八阶段的示例任务
```

## 与两原包的关系

- **bonincode-skills**（60 技能）：贡献证据门链（verification → ai-self-verification → qa-gate → source-driven-development）、需求 registry、parallel agents 成本治理、/ship fan-out 等设计。BCH 只保留经审计精选并重写的部分；其余合并或丢弃，逐项去向见 [MIGRATION.md](MIGRATION.md)。
- **Bonin Loop Engineering (BLE)**：贡献 red-first、maker-checker、四维预算、STATE 三层记忆、lessons 晋升、pattern 治理元数据。BLE 的引擎与安全宣称经审计多为「文档有、代码无」，BCH 只继承其设计思想，机制全部按可执行、可测重写。
- 两包共同的病——宣称大于实现、安全只在文档、缺人工批准门、清单漂移、重复镜像——是 BCH 的设计约束来源，逐条对应到 GOVERNANCE 与 ARCHITECTURE 的机制。

所有 BCH 文本均为重新撰写；原包只作为审计与设计输入，不复制其脚本与原文。

## 服务 / Services

BCH 本体 MIT 开源、免费使用。如果你想把这套治理方式落到自己的团队或项目里，维护者 Bonin Code 提供三类工程服务：

- **Harness 审计**：审查你现有的 AI 编码/agent 流程，指出缺失的证据门、人工批准点和数字宣称来源绑定，给出可执行的整改清单。
- **落地陪跑**：把 BCH 的 skills、loop 协议和批准分级适配到你的仓库与 IDE（Claude / Gemini / Cursor / Codex），并用一个真实任务走完 E2E 验证。
- **定制开发**：面向大型软件与 AI agent 项目的 harness 定制、系统集成与交付流程建设。

合作方式：先做一次小范围审计确认问题与范围，再报价，不预设套餐价。联系：GitHub [@bonincodex](https://github.com/bonincodex) · Dev.to [@codebonin](https://dev.to/codebonin) · Hashnode [bonincode.hashnode.dev](https://bonincode.hashnode.dev/)

Bonin Code Harness itself is MIT-licensed and free to use. If you want this governance approach applied to your own team or project, the maintainer offers three kinds of engineering services:

- **Harness audit** — review your current AI coding / agent workflow for missing evidence gates, human approval points, and source-bound numeric claims, with an actionable remediation list.
- **Adoption support** — adapt BCH skills, loop protocol, and approval tiers to your repository and IDE (Claude / Gemini / Cursor / Codex), validated end-to-end on a real task.
- **Custom development** — harness customization, system integration, and delivery-process building for large software and AI-agent projects.

Engagements start with a small scoped audit before any quote; there are no preset packages. Contact: GitHub [@bonincodex](https://github.com/bonincodex) · Dev.to [@codebonin](https://dev.to/codebonin) · Hashnode [bonincode.hashnode.dev](https://bonincode.hashnode.dev/)

## 状态声明

- 版本 v0.2.0，已公开于 GitHub 仓库 bonincodex/bonincode-harness，MIT 许可证；尚无包管理器安装渠道。
- 文档规格 ≠ 已实现。实现状态只认 `reference/` 的代码与测试结果；技能与角色文件是 playbook，不是运行时强制。
- 任何对外宣称（性能、覆盖率、安全性）必须走 [GOVERNANCE.md](GOVERNANCE.md) 的证据模型绑定来源后才能发出。
