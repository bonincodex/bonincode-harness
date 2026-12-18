---
name: shipping-and-launch
description: "Use when preparing a release or launch: GO/NO-GO decision, human approval, rollback plan, and post-release verification."
version: 0.1.0
rigor: L2-L3
approval: A2
triggers:
  - "preparing a release/launch"
  - "GO/NO-GO decision"
  - "post-release verification"
---

# shipping-and-launch

默认 rigor：L2-L3；批准等级：A2（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 准备发布/上线时
- 做 GO/NO-GO 裁决时
- 发布后验证与收尾时

## 何时不用

- 本地构建或内部预览（不对外）时，仍需 verification

## 步骤

1. 汇总发布清单（templates/RELEASE-CHECKLIST.md）：验收证据、评审结论、已知问题。
2. GO/NO-GO 由 judge/评审建议 + 人工裁决；NO-GO 项清零或显式豁免才 GO。
3. 回滚预案齐备：回滚版本/命令/执行人/验证证据；无预案不发布。
4. 人工批准绑定发布范围（版本、环境、时间窗）；批准后才执行，执行留痕。
5. 小变更豁免只豁免部分流程（如多 persona 评审），不豁免批准与回滚预案；豁免条件事先声明。
6. 发布后冒烟验证 + 关键指标观察，证据落盘；异常按预案回滚，不临场硬扛。
7. 发布记录与 lessons 交复盘阶段。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 发布清单与 GO/NO-GO 记录
- 人工批准记录
- 冒烟验证结果

## 批准点

- 发布为 A2，必须人工批准；回滚同样按实际影响定级
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 无回滚预案就发布
- 把评审通过当发布批准
- 发布后不验证就宣称成功

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [supply-chain-security](../supply-chain-security/SKILL.md)
- [data-migration-safety](../data-migration-safety/SKILL.md)
