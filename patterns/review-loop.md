# review-loop — 评审循环

## 治理元数据

| 字段 | 值 |
|---|---|
| level | L1 |
| cadence | on-demand |
| cost | medium |
| denylistTouched | false |
| autoMerge | false |
| humanGate | true |
| rigor | L1-L2 |
| version | 0.1.0 |

元数据以 [registry.json](../registry.json) 为准；autoMerge 恒为 false，合并/发布永远走人工批准（A2）。

## 目标

多 persona 并行独立审查 → judge 合并裁决 → 修复 → 复审，直到 BLOCK 清零。

## 流程

1. INIT：diff、acceptance、证据包、fan-out 预算批准。
2. fan-out：code-review / security-reviewer 等并行独立审查（隔离上下文）。
3. judge 合并：GO/NO-GO 建议 + 必须修复项。
4. 修复后只复审变更面与 BLOCK 项。

## Gate

- judge：合并裁决
- human：合并批准（A2）
- 状态机、预算、stall、kill 与 gate hash 规则见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md)。

## 终止

- DONE：BLOCK 清零 + judge GO
- ESCALATE：评审分歧无法裁决/预算耗尽

## 预算与批准

- 启动前声明四维预算（tokens/iterations/duration/cost）；常驻 cadence 需单独人工批准。
- 触 denylist 的步骤升 L3 + 人工门；denylist 命中自动写入即 HALTED。
