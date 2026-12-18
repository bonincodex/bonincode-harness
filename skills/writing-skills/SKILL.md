---
name: writing-skills
description: "Use when creating or revising a BCH skill so it has trigger-based description, evidence and approval points, and stays consistent with registry.json."
version: 0.1.0
rigor: L1-L2
approval: A1
triggers:
  - "creating a new skill"
  - "revising an existing skill"
  - "skill quality review"
---

# writing-skills

默认 rigor：L1-L2；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 新建或修订技能时
- 技能评审/一致性检查时
- lessons 晋升目标是技能文件时

## 何时不用

- 一次性任务说明（写进任务包即可）

## 步骤

1. 先证明需要：现有技能覆盖不了、且同类任务会复现；一次性做法不建技能。
2. Frontmatter 齐全：name、description（Use when... 触发式）、version、rigor、approval、triggers。
3. 正文结构：何时用/不用、步骤、证据要求、批准点、反模式；60-120 行精炼可执行。
4. 批准点与治理层对齐：涉及 A2 的步骤显式写人工门；不写无门不可逆指令。
5. 登记 registry.json 并校验一致（name/path/version/rigor/approval 与文件相符）。
6. 用可自动校验的检查验收：frontmatter 完整、链接有效、与 registry 一致；不用自评分。
7. 修订走版本递增 + CHANGELOG；晋升类修订附 lesson 依据。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 技能文件与 registry 条目
- 一致性检查结果

## 批准点

- 新技能进包需人工批准；修订核心技能同 RSI 晋升流程
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- description 写成营销文案而非触发条件
- 复制外部技能原文
- 技能与 registry 漂移各说各话

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [using-skills](../using-skills/SKILL.md)
- [skill-telemetry](../skill-telemetry/SKILL.md)
