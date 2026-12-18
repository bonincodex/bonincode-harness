---
name: security-hardening
description: "Use when a change touches auth, input handling, secrets, permissions, or any security-sensitive surface, or when auditing for blind spots."
version: 0.1.0
rigor: L2-L3
approval: A1
triggers:
  - "auth/session/permission changes"
  - "user input handling"
  - "secrets or credentials involved"
  - "security audit"
---

# security-hardening

默认 rigor：L2-L3；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 改动触及 auth/会话/权限/输入处理/密钥时
- 发布前安全审查时
- 怀疑有安全盲点需要系统排查时

## 何时不用

- 纯文案/样式改动且不触数据面时

## 步骤

1. 先画信任边界：输入从哪来、权限在哪查、密钥在哪用；边界不清先停。
2. 输入：默认不可信，校验类型/长度/范围；输出编码防注入；参数传递不用 shell 拼接。
3. 权限：最小权限、服务端校验、不靠前端隐藏；越权用例写进验收 gate。
4. 密钥：只走环境/凭据通道，不入仓、不进日志/prompt/STATE；泄露即轮换并记 lesson。
5. 盲点排查：错误路径、超时、并发、回滚路径的安全性；日志脱敏字段级检查。
6. 依赖与配置：默认不安全项（宽松 CORS、debug 开关、管理员默认）逐项确认。
7. 产出：风险清单（等级+定位+修复/豁免理由）；豁免需人工批准并记录。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 信任边界说明
- 越权/注入用例的 gate 结果
- 风险清单与处置

## 批准点

- 触 denylist（auth/payments/密钥）为 L3 + 人工门；安全豁免需人工批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 把安全写成文档口号、无可运行检查
- 密钥进仓库或日志
- 只查正常路径不查错误/回滚路径

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [supply-chain-security](../supply-chain-security/SKILL.md)
- [code-review](../code-review/SKILL.md)
