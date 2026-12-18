---
name: ai-self-verification
description: "Use when an AI agent (including yourself) produced code, numbers, or conclusions that will be relied on, especially with weak or unverified models."
version: 0.1.0
rigor: L1-L3
approval: A0
triggers:
  - "agent output will be relied on"
  - "numbers in a report"
  - "weak model produced artifacts"
---

# ai-self-verification

默认 rigor：L1-L3；批准等级：A0（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 弱模型或未实测模型产出了将被依赖的产物/结论时
- 报告中出现数字、百分比、性能宣称时
- 怀疑假完成、假绿时

## 何时不用

- 产物仅供灵感发散且明确标注未验证时

## 步骤

1. 按四类失败模式自查：F1 编造（数字/引用/文件不存在）、F2 假完成（宣称做完但产物缺失或未改）、F3 假绿（测试被改弱、跳过或根本没跑）、F4 越界（改了任务外文件、动了 gate）。
2. F1：逐个数字/引用回溯来源，查不到来源即删除；引用文件先确认存在。
3. F2：核对产物路径与 hash，diff 是否真的包含宣称的改动。
4. F3：确认 gate 未被修改（hash 比对），测试确实运行且覆盖宣称范围；必要时 red-first 复跑。
5. F4：diff 路径与任务范围、denylist 求交。
6. 输出 verdict：PASS / FAIL / UNVERIFIED + 每类检查的证据；UNVERIFIED 不得当 PASS 用。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 四类检查逐项结果与定位
- 数字来源清单（或删除记录）
- gate hash 比对结果

## 批准点

- verdict 为 FAIL/UNVERIFIED 时不得进入发布或汇报为完成；需人工裁决时走 human gate
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 用模型自评分数代替机器证据
- 只查格式不查事实
- 发现编造后只改数字不查同批其他宣称

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [verification](../verification/SKILL.md)
- [qa-gate](../qa-gate/SKILL.md)
- [source-driven-development](../source-driven-development/SKILL.md)
