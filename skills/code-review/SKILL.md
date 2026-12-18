---
name: code-review
description: "Use when reviewing a diff or pull request for correctness, security, design, tests, and maintainability before merge or release."
version: 0.1.0
rigor: L1-L3
approval: A0
triggers:
  - "reviewing a diff/PR"
  - "pre-merge check"
  - "receiving review feedback"
---

# code-review

默认 rigor：L1-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 合并/发布前审查 diff 时
- 多 persona 评审的单路审查时
- 处理评审反馈、决定接受或反驳时

## 何时不用

- 作者自检（那是 verification，不能替代独立评审）

## 步骤

1. 先看验收与证据：改动是否对应需求 id，证据是否覆盖宣称。
2. 五轴审查：正确性（边界/错误处理）、安全（输入/权限/密钥）、设计（边界/契约/invariants）、测试（覆盖关键 20%、假绿）、可维护（命名/重复/文档）。
3. 问题分级：BLOCK（必须改）/ SHOULD（应改）/ NIT（可选），每条给定位与理由。
4. 只审 diff 及其影响面；范围外问题记为新任务，不扩大本次合并。
5. 结论明确：APPROVE / REQUEST_CHANGES / BLOCK + 依据；不写含糊的「大体不错」。
6. 收到反馈时逐条回应：接受并改、或以证据反驳，不无声忽略 BLOCK 项。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 分级问题清单与定位
- 审查结论与依据
- BLOCK 项的关闭证据

## 批准点

- 评审结论不替代合并批准；合并为 A2 需人工批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 只看风格不看正确性与安全
- 作者自己评审自己（maker=checker）
- BLOCK 项被口头带过

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [security-hardening](../security-hardening/SKILL.md)
- [qa-gate](../qa-gate/SKILL.md)
