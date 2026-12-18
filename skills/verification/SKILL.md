---
name: verification
description: "Use when about to claim work is done, fixed, passing, or complete, or when reviewing another agent's completion claim."
version: 0.1.0
rigor: L0-L3
approval: A0
triggers:
  - "claiming done/fixed/passing"
  - "reviewing a handoff"
  - "before reporting results"
---

# verification

默认 rigor：L0-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 准备宣称任务完成、修复成功、测试通过时
- 收到 worker 的 handoff 需要验收时
- 向用户汇报结果前

## 何时不用

- 只是探索性尝试且不宣称结论时（仍建议留痕）
- 纯讨论、无产物时

## 步骤

1. 把宣称拆成可判定条目：做了什么、影响范围、预期结果，逐条对应验收条件。
2. 为每条宣称找机器证据：实际运行的命令 + exit code + 关键输出，或产物路径 + hash。
3. 证据必须是本次实际运行的结果；转述、预估、旧日志一律不算。
4. 核对证据覆盖宣称范围：测了 A 不能宣称 B 也好；部分通过就如实报部分。
5. 数字宣称单独检查来源绑定（测量命令/数据源），无来源删除或降级为定性。
6. 证据不足时结论降级为「未验证」，并写明还差什么验证。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 命令与 exit code 原文（摘录关键行）
- 产物路径 + hash 或可复现步骤
- 未验证项的显式清单

## 批准点

- 无批准点（A0 只读验证）；验证中发现需 A2 动作才能继续时停下走人工门
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 「应该没问题」「看起来对」式完成宣称
- 用旧的通过记录证明当前状态
- 只报通过项、藏失败项
- 把 proxy/demo 结果报成真实结果

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [ai-self-verification](../ai-self-verification/SKILL.md)
- [qa-gate](../qa-gate/SKILL.md)
