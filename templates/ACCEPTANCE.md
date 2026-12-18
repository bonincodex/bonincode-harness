# ACCEPTANCE — <任务名>

> 模板：每条验收必须绑定 script / judge / human 之一（见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md) §4）。loop 启动后本文件 hash 锁定，不可编辑。

- 任务 id：<...>
- 需求 id：<R-xxx>
- rigor：L0-L3
- 预算：tokens <..> / iterations <..> / duration <..> / cost <..>

| # | 验收条件 | gate | 判定方式 | 证据要求 |
|---|---|---|---|---|
| 1 | <可判定条件> | script | `<verify 命令>` exit 0 | 命令 + exit code + 输出摘录 |
| 2 | <质量类条件> | judge | rubric：<判据> | 结构化 verdict + 依据 |
| 3 | <需人裁决条件> | human | 人工批准记录 | 批准人/时间/范围 |

## Red-first 记录
- verify 首跑结果（必须红）：<命令、exit code、失败摘要>
- green-start 豁免（如有）：<批准记录>

## 非目标 / 范围外
<明确不验收什么，防止范围漂移>

## Denylist 触及
<无 / 列出路径与对应人工门>
