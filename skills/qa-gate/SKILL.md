---
name: qa-gate
description: "Use when deciding whether a change may proceed to review or release, or when defining quantitative quality thresholds for a project."
version: 0.1.0
rigor: L1-L3
approval: A0
triggers:
  - "pre-review quality decision"
  - "defining coverage/mutation thresholds"
  - "flaky tests blocking"
---

# qa-gate

默认 rigor：L1-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 变更进入评审/发布前的量化把关
- 为项目声明质量阈值（覆盖、mutation、flaky 策略）时
- 测试结果含糊、需要 BLOCK/PASS 裁决时

## 何时不用

- L0 探索性改动且不进主线时（仍需 verification）

## 步骤

1. 先声明阈值再跑门：阈值写进项目 STATE/验收，跑完不许事后改阈值迁就结果。
2. 跑分层测试：单元/集成/E2E 按项目声明；记录命令、exit code、通过数。
3. 查关键 20% 清单：错误处理、安全边界、空/极端输入、并发与超时——AI 最常跳过的部分逐项确认有覆盖或显式豁免。
4. Flaky 处理：重跑策略事先声明（如连跑 3 次全绿才算过），禁止「重跑到绿为止」。
5. Mutation/覆盖等指标只报实测值并绑来源；未测的指标写「未测」，不估算。
6. 输出 PASS / BLOCK + 证据；BLOCK 列出必须修复项，退回实现阶段。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 测试命令、exit code、通过/失败计数
- 阈值声明位置与实测值对照
- flaky 重跑记录

## 批准点

- BLOCK 不得被实现者自行推翻；推翻需 judge 或人工裁决并记录理由
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 事后降低阈值让结果变绿
- 删/跳过失败测试过门
- 用覆盖率数字代替关键路径检查

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [verification](../verification/SKILL.md)
- [incremental-implementation](../incremental-implementation/SKILL.md)
