# CHANGELOG

本文件记录 BCH 的版本变更。版本号与 [registry.json](registry.json) 的 `version` 一致；技能/角色/pattern 的单项版本在 registry 中登记。

## 0.2.0 — 2026-12-18

- IDE 适配层由 registry 生成（102 文件，幂等 + `--check`，见下「新增（IDE 适配层）」条目）。
- 真实项目 E2E 试跑通过：数字宣称预检按 BCH 八阶段合入 autoaigc（本地），报告见 [E2E-TRIAL.md](E2E-TRIAL.md)；摩擦点 F1–F5 已登记为 RSI 提案，未无门自改核心。
- 新增 MIT LICENSE；首发 GitHub 仓库 bonincodex/bonincode-harness。

## 0.1.0 — 2026-12-18（内部构建，未对外发布）

首个合并版本，由 bonincode-skills 与 Bonin Loop Engineering 两包审计后重写而成（映射见 [MIGRATION.md](MIGRATION.md)）。

### 新增
- 四层架构：技能 / 循环引擎 / 治理 / RSI（[ARCHITECTURE.md](ARCHITECTURE.md)）。
- Adaptive rigor L0–L3 与批准分级 A0–A3；风险覆盖能力、批准不可代理冒充。
- 治理层：人工门、证据模型（完成宣称绑机器证据、数字宣称绑来源）、沙箱与凭据隔离、denylist、kill switch 三档、回滚（[GOVERNANCE.md](GOVERNANCE.md)）。
- RSI 有门自改进：结构化 lessons、≥2 次晋升、人工批准、回归集、防退化门、telemetry 隐私白名单（[RSI.md](RSI.md)）。
- Loop 协议规格：状态机、red-first、maker-checker、三级 gate、四维预算 + stall、检查点/resume、gate immutability hash（[LOOP-PROTOCOL.md](LOOP-PROTOCOL.md)）。
- E2E 八阶段流程与大型项目 / AI agent 项目两种裁剪（[E2E-WORKFLOW.md](E2E-WORKFLOW.md)）。
- 21 个精选技能、8 个角色、6 个 loop pattern、7 个模板、1 个 E2E 示例；registry.json 单一事实源。

### 新增（IDE 适配层）
- `tools/generate_adapters.py`：零依赖生成器，从 registry.json 生成 IDE 适配层——`.claude/commands/` + `.claude/agents/`、`.gemini/commands/`、`.cursor/rules/`、`AGENTS.md`（Codex/通用）、`.claude-plugin/plugin.json`，共 102 个文件；每个文件标注 generated/do-not-edit 与来源 registry 条目 id。生成器幂等、只写生成位置、支持 `--check`；映射登记在 registry.json 的 `adapters` 段。测试在 `tools/tests/`。

### 状态说明
- 引擎层为协议规格；零依赖 Python 参考实现位于 `reference/`（并行构建），其实现与测试状态以该目录为准。
- 未对外发布，无安装渠道；不宣称任何未实测的性能/安全指标。
