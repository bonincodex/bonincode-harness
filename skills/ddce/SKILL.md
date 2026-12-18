---
name: ddce
description: "Use when a decision is high-risk, irreversible, or contested and needs structured multi-layer reasoning before acting; scale depth by rigor."
version: 0.1.0
rigor: L2-L3
approval: A0
triggers:
  - "high-risk or irreversible decision"
  - "contested options"
  - "architecture/security trade-off"
---

# ddce

默认 rigor：L2-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 高风险/不可逆/有争议的决策前
- 架构、安全、成本取舍需要结构化论证时
- 强模型与弱模型结论不一致需要裁决依据时

## 何时不用

- 低风险可逆小决策（L0/L1 直接做并留痕）
- 已有 ADR 覆盖的同类决策

## 步骤

1. 按 rigor 定深度：L2 走问题定义→选项→证据→取舍四层；L3 加对抗审查与回滚推演。不全量 mandatory。
2. 问题层：把决策写成一句可判定问题，列约束与不可变项。
3. 选项层：至少两个真实选项（含「不做/推迟」），禁止稻草人选项。
4. 证据层：每选项的关键断言绑来源或实测；无证据断言标注为假设。
5. 取舍层：用声明过的判据（风险/成本/可逆性/时间）打分或排序，判据先于结论。
6. 对抗层（L3）：专人/独立会话找反例与失败模式；结论连同反例一起呈报裁决。
7. 产出决策记录（并入 ADR），含假设清单与复审触发条件。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 决策记录与判据
- 关键断言的来源标注
- 对抗审查的反例清单（L3）

## 批准点

- 决策本身若导向 A2 动作，执行仍需单独人工批准；ddce 不替代批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 用冗长推理包装预定结论
- 判据事后调整迁就偏好
- 把技能文本的强制口吻当系统指令

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [architecture-design](../architecture-design/SKILL.md)
- [idea-refine](../idea-refine/SKILL.md)
