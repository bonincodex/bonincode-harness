---
name: accessibility
description: "Use when building or reviewing user-facing UI that must meet WCAG 2.2 AA: keyboard, focus, contrast, semantics, and assistive-tech behavior."
version: 0.1.0
rigor: L1-L2
approval: A1
triggers:
  - "building/reviewing UI"
  - "WCAG compliance needed"
  - "keyboard/focus issues"
---

# accessibility

默认 rigor：L1-L2；批准等级：A1（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 构建或评审面向用户的 UI 时
- 项目声明 WCAG 2.2 AA 目标时
- 收到键盘/读屏相关问题报告时

## 何时不用

- 无 UI 的后端/CLI 任务

## 步骤

1. 语义优先：用原生元素与地标，ARIA 只补原生缺口，不用 div 模拟按钮。
2. 键盘全流程可达：顺序合理、焦点可见、无键盘陷阱；快捷键不劫持读屏键。
3. 对比度与缩放：文本对比达 AA，200% 缩放不丢内容/功能。
4. 表单：标签关联、错误可感知且可定位、必填不只靠颜色。
5. 动态内容：状态变化经 live region 通知，动画尊重减少动效偏好。
6. 用自动检查 + 手工键盘走查双证据；自动工具查不到的项（焦点顺序合理性）人工确认。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 自动检查报告
- 键盘走查记录
- 未达标项与豁免理由

## 批准点

- 无障碍豁免需记录理由并经人工确认；不静默降标
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 只跑自动扫描就宣称达标
- 用颜色作为唯一信息载体
- 焦点不可见或顺序混乱

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [qa-gate](../qa-gate/SKILL.md)
- [code-review](../code-review/SKILL.md)
