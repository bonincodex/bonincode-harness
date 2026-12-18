---
name: parallel-agents
description: "Use when fanning work out to multiple agents in parallel and need budget governance, isolation, and diminishing-returns stopping rules."
version: 0.1.0
rigor: L1-L3
approval: A2
triggers:
  - "parallel fan-out planned"
  - "multi-persona review"
  - "cost of parallelism unclear"
---

# parallel-agents

默认 rigor：L1-L3；批准等级：A2（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 任务可分解为独立子任务、考虑并行加速时
- 多 persona 并行评审时
- 需要评估并行成本收益时

## 何时不用

- 子任务强依赖、串行更便宜时
- 单 agent 可在预算内完成时

## 步骤

1. 先算账：预估每路 token/成本与总预算，写明收益（省时/覆盖面）；不划算就不并行。
2. 并行启动前取得预算批准（花钱面为 A2）；预算池共享、聚合记账，不按路重置。
3. 每路隔离上下文与工作区，只给最小任务包；worker 间不互调，经 orchestrator 交接。
4. 模型路由：简单路用便宜模型，裁决路用强模型；路由决定记录在案。
5. 收益递减停止：新增一路的边际发现趋零时停止 fan-out，不为并行而并行。
6. 汇总只认结构化 handoff（产物+证据），orchestrator 不转述补全缺失证据。
7. 结束报 dispatch cost report：实际消耗 vs 预算、每路产出。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 预算预估与批准记录
- 每路 handoff 与证据
- 实际成本报告

## 批准点

- 启动 fan-out 前人工批准总预算；超预算自动停并升级
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 默认三路 fan-out 不算账
- 多路共用同一工作区互相踩踏
- 用并行数量冒充质量

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [context-engineering](../context-engineering/SKILL.md)
- [loop-engineering](../loop-engineering/SKILL.md)
- [code-review](../code-review/SKILL.md)
