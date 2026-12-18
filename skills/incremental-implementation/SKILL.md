---
name: incremental-implementation
description: "Use when implementing a feature or fix in small verifiable slices with tests first, instead of one large unreviewable change."
version: 0.1.0
rigor: L1-L3
approval: A1
triggers:
  - "implementing a feature/fix"
  - "large change needs slicing"
  - "TDD workflow"
---

# incremental-implementation

默认 rigor：L1-L3；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 实现功能或修复，需要可验证的小步推进时
- 大改动需要切片以便并行与评审时
- 任务验收已绑定 script gate 时

## 何时不用

- 纯文档/配置小改（仍需 verification）
- 探索性原型且明确标注不进主线时

## 步骤

1. 按验收条件切最小可验证切片：每片有自己的 gate，先红后绿。
2. 每片先写/确认失败测试（red），再写最小实现转绿，最后重构保绿。
3. 只改切片范围内的文件；范围外改动单独成片并说明理由。
4. 每片完成即跑 gate 并留证据（命令+exit code），不攒到最后一起验证。
5. 切片间保持主线可用：不提交已知坏掉的中间状态（或明确隔离在分支）。
6. 全部切片绿后交 checker 独立验证，自己不宣称最终完成。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 每切片的 red→green 记录
- diff 范围与切片对应关系
- gate 运行输出

## 批准点

- 本地可逆写为 A1；推送/合并为 A2 需人工批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 一次写完所有代码再补测试
- 改测试迁就实现（假绿）
- 大 diff 无切片、评审无从下手

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [qa-gate](../qa-gate/SKILL.md)
- [loop-engineering](../loop-engineering/SKILL.md)
- [code-review](../code-review/SKILL.md)
