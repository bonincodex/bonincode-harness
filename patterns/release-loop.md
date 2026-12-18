# release-loop — 发布循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L3 |
| cadence | on-demand |
| cost | medium |
| denylistTouched | true |
| autoMerge | false |
| humanGate | true |
| rigor | L2-L3 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

从 GO/NO-GO 材料到发布后冒烟验证的受控发布；每步有门、有回滚。

## 流程

1. INIT：发布清单、版本、环境、回滚预案。
2. 预检：验收证据、评审结论、依赖与迁移检查。
3. human gate：人工批准绑定范围后才执行。
4. 执行发布 → 冒烟验证 → 观察窗口；异常按预案回滚。

## Gate

- script：冒烟与健康检查
- human：发布批准（A2）与回滚裁决
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：冒烟绿 + 发布记录落盘
- ESCALATE：NO-GO/冒烟失败待裁决
- HALTED：kill

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
