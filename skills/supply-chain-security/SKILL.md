---
name: supply-chain-security
description: "Use when adding or updating dependencies, build tooling, install scripts, or anything that pulls third-party code into the project."
version: 0.1.0
rigor: L1-L3
approval: A2
triggers:
  - "adding/updating a dependency"
  - "install scripts or CI changes"
  - "third-party code entering repo"
---

# supply-chain-security

默认 rigor：L1-L3；批准等级：A2（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 新增/升级依赖时
- 引入安装脚本、CI 流水线、第三方代码时
- 发布物构成审查时

## 何时不用

- 只用已钉住版本的既有依赖且不变更时

## 步骤

1. 新增依赖先批准：说明用途、替代方案（自写/已有依赖）、维护状态与许可证。
2. 版本钉住并锁文件入仓；禁止浮动引用让上游更新直达全部环境。
3. 核对来源：官方仓库/注册表、发布者、完整性校验（hash/签名，如生态支持）。
4. 安装脚本按代码审查：无无确认递归删除、无远程下载执行、无管理员默认。
5. 发布物由构建生成，不分发依赖目录与构建中间物；LICENSE 与仓库信息一致可校验。
6. 漏洞响应：已知漏洞的处置时限与升级路径写进项目 STATE。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 依赖批准记录与版本锁定
- 来源与完整性核对记录
- 安装脚本审查结论

## 批准点

- 新增依赖与 CI 变更为 A2，需人工批准
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 为小功能拉入大依赖树
- curl|sh 式安装
- 全局 junction 直连上游、无版本钉住

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [security-hardening](../security-hardening/SKILL.md)
- [shipping-and-launch](../shipping-and-launch/SKILL.md)
