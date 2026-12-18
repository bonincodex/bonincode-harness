# feature-loop — 功能实现循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L2 |
| cadence | on-demand |
| cost | medium |
| denylistTouched | false |
| autoMerge | false |
| humanGate | true |
| rigor | L1-L3 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

把一个已分解的功能任务从 acceptance 做到 script gate 全绿并交评审。

## 流程

1. INIT：装载任务包、acceptance、预算、denylist，记录 gate hash。
2. RED_PROOF：verify 先红。
3. PLAN→ACT→VERIFY 迭代：implementer 切片实现，checker 独立验证。
4. PASS 后进 GATE 汇总，交 judge/评审。

## Gate

- script：每条 acceptance 的 verify 命令
- judge：质量类条件（L2+）
- human：合并/发布前批准
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：gate 全绿 + handoff 落盘
- ESCALATE：stall/预算耗尽/green-start
- HALTED：kill/denylist/gate 篡改

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
