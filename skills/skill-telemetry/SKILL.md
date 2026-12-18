---
name: skill-telemetry
description: "Use when measuring whether skills prevent or miss failures, under a strict privacy field whitelist."
version: 0.1.0
rigor: L1-L2
approval: A1
triggers:
  - "measuring skill effectiveness"
  - "prevented/missed analysis"
  - "telemetry design review"
---

# skill-telemetry

默认 rigor：L1-L2；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 度量技能 prevented/missed 效果时
- 设计或审查 telemetry 字段时
- RSI 复盘需要数据支撑时

## 何时不用

- 无度量需求时不采集——默认不记

## 步骤

1. 只记白名单字段：skill name/version、rigor、approval、时间戳（到小时）、结果枚举、预算聚合、lesson category 计数。
2. 禁止字段：任务原文、prompt、输入/输出摘要、session_id、用户标识、自由文本。
3. prevented/missed 判定要有证据链接（lesson/gate 记录），不凭感觉打标。
4. 聚合优先：报表用聚合数字，原始事件默认 90 天删除；留存策略写进 STATE。
5. 新增字段走人工批准并更新 RSI.md 白名单表；白名单外默认不记。
6. A/B 比较技能版本时控制 rigor/任务类型变量，结论标注样本量与不确定性。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 字段清单与白名单对照
- 聚合报表与样本量

## 批准点

- 新增采集字段需人工批准；涉及用户数据时先过 security-hardening
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 记录 task_context/摘要夹带 PII
- 用 telemetry 做用户行为画像
- 小样本结论当定论

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [writing-skills](../writing-skills/SKILL.md)
- [ai-self-verification](../ai-self-verification/SKILL.md)
