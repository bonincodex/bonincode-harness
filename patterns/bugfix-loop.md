# bugfix-loop — 缺陷修复循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L2 |
| cadence | on-demand |
| cost | low-medium |
| denylistTouched | false |
| autoMerge | false |
| humanGate | true |
| rigor | L1-L3 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

先复现、再修复、后防回归：把 bug 变成一条能红的测试再修绿。

## 流程

1. INIT：缺陷描述、影响范围、预算。
2. RED_PROOF：复现用例必须失败（红不出来说明复现无效，停）。
3. PLAN→ACT→VERIFY：最小修复 + 回归测试全跑。
4. GATE：checker 确认复现转绿且无新失败。

## Gate

- script：复现用例 + 回归集
- human：涉及生产数据/热修复发布时批准
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：复现绿 + 回归绿
- ESCALATE：无法复现/根因不明超预算
- HALTED：kill/denylist

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
