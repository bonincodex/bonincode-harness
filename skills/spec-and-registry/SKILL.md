---
name: spec-and-registry
description: "Use when turning user intent into a spec and a persistent requirement registry that survives across sessions and agents."
version: 0.1.0
rigor: L1-L3
approval: A1
triggers:
  - "new feature/project intake"
  - "requirements drifting between sessions"
  - "spec needed before implementation"
---

# spec-and-registry

默认 rigor：L1-L3；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 新项目/新功能 intake，需要把意图落成规格时
- 需求跨会话、跨 agent 传递怕漂移时
- 实现前需要可判定的验收口径时

## 何时不用

- L0 小改动且验收口径一句话可判定（直接写进任务包）

## 步骤

1. 用 templates/PRD.md 写规格：目标、非目标、用户/场景、约束、风险。
2. 每条需求登记 registry：id、描述、验收口径、优先级、状态；无验收口径不登记。
3. 验收口径必须可绑定 gate（script/judge/human），写不出 gate 的需求先澄清。
4. 规格与 registry 一起版本化落盘；变更走显式修订并记录理由，不口头漂移。
5. 实现与评审时以 registry id 引用需求；完成状态回写 registry 并附证据链接。
6. 冲突需求（与 invariants/denylist 冲突）当场升级裁决，不带进实现。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- PRD 与 registry 文件路径 + 版本
- 需求 id 与验收 gate 的对应表
- 变更记录

## 批准点

- 范围与非目标需人工确认后才进入架构阶段；范围扩大重新确认
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 规格只活在对话里
- 需求无验收口径就开工
- 实现中途悄悄改需求不回写 registry

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [idea-refine](../idea-refine/SKILL.md)
- [architecture-design](../architecture-design/SKILL.md)
