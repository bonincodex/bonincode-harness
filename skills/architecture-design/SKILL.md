---
name: architecture-design
description: "Use when making or reviewing structural decisions: module boundaries, data model, interfaces, invariants, or technology choices."
version: 0.1.0
rigor: L1-L3
approval: A1
triggers:
  - "structural decision needed"
  - "module/interface boundaries"
  - "technology selection"
---

# architecture-design

默认 rigor：L1-L3；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 需要定模块边界、数据模型、接口契约时
- 选型或重大重构决策时
- 守护既有架构不被实现侵蚀时

## 何时不用

- 局部实现细节、不影响边界与契约时

## 步骤

1. 先列约束与 invariants（不可变项），再谈方案；invariants 落盘供 diff 检查。
2. 关键决策写 ADR（templates/ADR.md）：背景、选项、取舍、后果、回滚方式。
3. 接口先于实现：契约（输入/输出/错误/版本策略）写清再派发并行任务。
4. 守护：实现 diff 与 invariants/ADR 对照，偏离要么改实现要么修订 ADR 并重新评审。
5. 选型证据化：候选方案的成本/风险/实测依据绑定来源，不凭印象。
6. 为 denylist 领域（auth/payments/数据）单独标注架构级约束与人工门。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- ADR 文件与 invariants 清单
- 接口契约文档
- 选型依据来源

## 批准点

- 触 denylist 或不可逆选型（数据模型、对外接口）需人工评审批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 先写代码后补架构叙事
- ADR 只写结论不写取舍
- invariants 只在脑子里、diff 无从检查

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [ddce](../ddce/SKILL.md)
- [spec-and-registry](../spec-and-registry/SKILL.md)
