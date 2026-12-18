---
name: loop-engineering
description: "Use when setting up or running an automated agent loop: red-first entry, maker-checker separation, budgets, stall handling, and kill switch."
version: 0.1.0
rigor: L1-L3
approval: A2
triggers:
  - "automated loop setup"
  - "recurring agent task"
  - "loop budget/stall issues"
---

# loop-engineering

默认 rigor：L1-L3；批准等级：A2（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 搭建或运行自动 agent loop 时
- 常驻/定时 loop 启用评估时
- loop 出现 stall、预算、假绿问题时

## 何时不用

- 单次人工驱动任务（用 incremental-implementation）

## 步骤

1. 启动检查：验收每条绑 gate、预算四维声明、denylist 与 kill switch 就绪、隔离工作区——缺一不启动。
2. Red-first 入场：verify 先跑必须红；green-start 默认停（见 LOOP-PROTOCOL）。
3. Maker-checker 分离：实现者不自验、不写自己的下一轮 prompt；judge 独立会话/模型。
4. 预算硬熔断：tokens/iterations/duration/cost 轮前+轮后检；计量用真实来源。
5. Stall 判定：归一化签名连续相同即停并升级，附各轮 diff 摘要。
6. Pattern 治理：level/cadence/cost/denylistTouched/autoMerge=false/humanGate 登记 registry；常驻 loop 单独批准。
7. 结束交 handoff + lessons；ESCALATE/HALTED 保留检查点现场。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 启动检查清单结果
- 预算声明与实际消耗
- gate 运行与 stall 记录

## 批准点

- 启动 loop（尤其常驻/花钱）为 A2 人工批准；autoMerge 恒为 false
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 无预算上限无人值守运行
- maker 自验自批
- kill switch 只写文档不接线

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [parallel-agents](../parallel-agents/SKILL.md)
- [verification](../verification/SKILL.md)
- [qa-gate](../qa-gate/SKILL.md)
