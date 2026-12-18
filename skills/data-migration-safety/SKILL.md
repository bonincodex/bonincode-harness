---
name: data-migration-safety
description: "Use when changing schemas or migrating data in any environment where rollback, locking, or data loss is a concern."
version: 0.1.0
rigor: L2-L3
approval: A2
triggers:
  - "schema change"
  - "data migration/backfill"
  - "destructive DDL"
---

# data-migration-safety

默认 rigor：L2-L3；批准等级：A2（分级定义见 [ARCHITECTURE.md](../../ARCHITECTURE.md)，任务 rigor 高于默认时以任务为准补门）。

## 何时用

- 改 schema、回填数据、破坏性 DDL 时
- 迁移涉及生产或不可重建数据时
- 部署顺序与兼容性需要设计时

## 何时不用

- 本地可丢弃的开发数据库重建时

## 步骤

1. 按 expand-migrate-contract 分步：先扩展（加列/新表，兼容旧代码），再迁移数据，最后收缩（删旧）。
2. 每步评估可逆性：可逆/需备份/不可逆；不可逆步单独人工批准。
3. 锁分析：大表 DDL 的锁时长与在线方案；避开高峰，设超时与中止条件。
4. 迁移前备份并验证可恢复（真恢复演练或校验），备份位置与保留期记录。
5. 部署顺序写清：代码与迁移谁先谁后、旧代码兼容窗口多长。
6. 迁移后校验：行数/校验和/抽样核对绑证据；异常走预定回滚，不临场 improvisation。

## 证据要求

完成宣称必须附机器证据（见 [GOVERNANCE.md](../../GOVERNANCE.md) §2），本技能至少留：

- 分步计划与可逆性分类
- 备份与恢复验证记录
- 迁移后校验结果

## 批准点

- 生产迁移与不可逆步为 A2 人工批准 + 回滚预案齐备
- A2 动作（推送/发布/合并/删除/花钱）一律人工批准；A3（密钥入仓、无门自改核心、伪造证据/批准）禁止。

## 反模式

- 一步到位改列类型/删列
- 无备份迁移
- 迁移脚本无幂等、无中止条件

## 失败与升级

- 步骤无法完成或证据拿不到时，如实报 UNVERIFIED / BLOCK 并写明缺什么，不降格宣称。
- 发现风险升级（触 denylist、影响面扩大）时立即升 rigor 并补门，必要时 ESCALATE 交人。
- 同类失败重复出现时写结构化 lesson（[templates/LESSON.md](../../templates/LESSON.md)），进入 RSI 计数。

## 相关技能

- [shipping-and-launch](../shipping-and-launch/SKILL.md)
- [architecture-design](../architecture-design/SKILL.md)
