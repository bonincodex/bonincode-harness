# rsi-loop — 自改进循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L2 |
| cadence | weekly |
| cost | low |
| denylistTouched | true |
| autoMerge | false |
| humanGate | true |
| rigor | L1-L2 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

lessons 计数 → 晋升提案 → 人工批准 → 写入 → 回归验证 → 观察期。

## 流程

1. 收集：结构化 lessons 入库计数。
2. 提案：同类 ≥2 次生成晋升提案（规则/目标/依据/风险）。
3. human gate：人工批准后写入并递增版本、同步 registry。
4. 回归集全跑；失败自动回滚并记新 lesson；观察期无同类复发才关闭。

## Gate

- script：回归集与一致性检查
- human：晋升批准（改技能/宪法）
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：晋升完成或本期无提案
- ESCALATE：回归失败/规则冲突

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
