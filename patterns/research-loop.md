# research-loop — 调研循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L1 |
| cadence | on-demand |
| cost | low-medium |
| denylistTouched | false |
| autoMerge | false |
| humanGate | false |
| rigor | L0-L2 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

围绕一个问题收集来源绑定的证据，产出可核查的调研结论，不做实现。

## 流程

1. INIT：问题、判据、预算、来源要求。
2. 收集：官方文档/源码/实测优先，外部内容标注来源与时间。
3. 交叉验证：关键断言至少两源或一源+实测；冲突显式记录。
4. 产出：结论逐条绑来源，无来源断言删除或标注假设。

## Gate

- judge：结论与来源对应检查（可选）
- human：结论导向 A2 决策时另行批准
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：报告落盘且断言全绑来源
- ESCALATE：来源不足/预算耗尽仍无结论

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
