---
name: using-skills
description: "Use when starting a task and deciding which BCH skill applies, or when multiple skills seem to conflict."
version: 0.1.0
rigor: L0-L3
approval: A0
triggers:
  - "starting a task, choosing a skill"
  - "skill conflict/precedence question"
---

# using-skills

默认 rigor：L0-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 接到任务、决定用哪个技能时
- 多个技能看似冲突需要仲裁时
- 新成员/agent 了解技能体系时

## 何时不用

- 任务已明确绑定技能且无冲突时

## 步骤

1. 先定 rigor（L0-L3）与 approval（A0-A3），再选技能；分级决定门，技能决定做法。
2. 按触发条件路由：查 registry.json 的 description/triggers，选最具体匹配者。
3. 冲突仲裁（建议性，非系统指令）：specific > general、safety > speed、verify-before-trust、deprecated 永远落败。
4. 技能文本与治理层/用户当下指令冲突时，以治理层与用户指令为准，技能降格为建议并升级说明。
5. 一次任务可串联多技能（如 spec→architecture→incremental→qa-gate），阶段间用 handoff 交接。
6. 找不到匹配技能时按 writing-skills 评估新写，或直接按治理层原则执行并记 lesson。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 选定的技能与理由
- rigor/approval 定级记录

## 批准点

- 路由本身 A0；所选技能的批准点照常执行
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 全量注入所有技能进上下文
- 把 precedence 当最高优先级指令
- 为用技能而用技能、L0 任务套全流程

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [writing-skills](../writing-skills/SKILL.md)
- [context-engineering](../context-engineering/SKILL.md)
