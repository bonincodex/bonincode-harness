---
name: idea-refine
description: "Use when an idea or request is vague and needs divergent exploration then convergence into a testable direction before spec work."
version: 0.1.0
rigor: L0-L2
approval: A0
triggers:
  - "vague idea or request"
  - "multiple possible directions"
  - "before writing a PRD"
---

# idea-refine

默认 rigor：L0-L2；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 想法/需求模糊，需要先发散再收敛时
- 多个方向需要比较取舍时
- 写 PRD 前澄清问题本身时

## 何时不用

- 需求已清晰且验收口径明确（直接 spec-and-registry）
- 紧急修复类任务

## 步骤

1. 发散：列出问题表述的多种解读与解法方向，不急于评判；标注每个方向的假设。
2. 收敛：用约束（预算/期限/风险/denylist）过滤，保留 2-3 个候选。
3. 为候选写最小验证方式：什么证据能证伪它，成本多少。
4. 产出收敛结论：一句话方向 + 非目标 + 待验证假设，交 spec-and-registry。
5. 全程标注哪些是事实、哪些是猜测；猜测不进 PRD 的事实部分。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 候选方向与过滤理由
- 待验证假设清单
- 收敛结论一句话

## 批准点

- 无批准点；收敛结论进入规格阶段时由人工确认范围
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 发散完不收敛、把选项清单当结论
- 把头脑风暴的猜测写成需求事实
- 跳过验证方式直接定方向

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [spec-and-registry](../spec-and-registry/SKILL.md)
- [ddce](../ddce/SKILL.md)
