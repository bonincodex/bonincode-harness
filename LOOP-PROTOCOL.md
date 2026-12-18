# LOOP-PROTOCOL — 循环引擎状态机规格

本文是规格；`reference/` 为其零依赖 Python 参考实现（并行构建）。规格中的强制机制必须在参考实现中有代码与测试对应，否则按未实现处理（见 [GOVERNANCE.md](GOVERNANCE.md) §3）。

## 1. 状态机

```
INIT ──► RED_PROOF ──► PLAN ──► ACT ──► VERIFY ──┬─ PASS ─► GATE ─► DONE
              │                                  ├─ FAIL ─► FEEDBACK ─► ACT
              └─ green-start ─► BAIL(ESCALATE)   ├─ STALL/BUDGET ─► ESCALATE
                                                 └─ KILL ─► HALTED
任意状态 ── kill marker / denylist 命中 / gate hash 变化 ──► HALTED
```

| 状态 | 含义 | 进入条件 | 退出 |
|---|---|---|---|
| INIT | 装载任务包、验收条件、预算、denylist；记录 gate hash | pattern 启动 | 配置校验通过 → RED_PROOF；校验失败 → ESCALATE |
| RED_PROOF | 先跑 verify，证明 gate 能失败 | INIT 完成 | verify 失败（红）→ PLAN；verify 通过（绿）→ BAIL，除非显式 `--allow-green-start` 且经批准 |
| PLAN | maker 产出本轮计划（改什么、为什么） | 红已证明，或 FEEDBACK 后 | 计划落盘 → ACT |
| ACT | maker 在隔离工作区执行改动 | PLAN 完成 | 改动完成 → VERIFY；超时/异常 → FEEDBACK 或 ESCALATE |
| VERIFY | checker 独立运行 gate | ACT 完成 | PASS → GATE；FAIL → FEEDBACK；stall/budget → ESCALATE |
| FEEDBACK | 把失败证据结构化喂回下一轮 | VERIFY FAIL | → PLAN（带失败样本）；轮次/预算耗尽 → ESCALATE |
| GATE | 三级 gate 汇总裁决（§4） | VERIFY PASS | 全过 → DONE；human gate 待批 → 停留等待；拒绝 → ESCALATE |
| DONE | 产物 + 证据 + handoff 落盘 | GATE 全过 | 终态 |
| ESCALATE | 交人处理，保留现场与检查点 | BAIL / stall / 预算 / 拒绝 | 终态（人工可新建 loop 从检查点续） |
| HALTED | kill / denylist / gate 篡改 | 任意状态触发 | 终态，不可 resume |

终止条件只有四种：DONE、ESCALATE、HALTED、以及人工取消。不存在「跑到自己觉得好了」。

## 2. 每轮必检（轮前 + 轮后）

1. **Kill marker**：per-loop pause / global pause-all / hard kill 三档真实读取（GOVERNANCE §6）。
2. **预算四维**：tokens / iterations / duration / cost，轮前预检 + 轮后实检，任一超限即熔断到 ESCALATE（§5）。
3. **Gate hash**：验收脚本、rubric、预算文件 hash 与 INIT 记录一致（§7）。
4. **Denylist diff**：本轮 diff 路径与 denylist 求交，命中即 HALTED（GOVERNANCE §5）。
5. **Stall signature**：失败输出归一化签名与历史比对（§5）。

任一检查本身失败（读不到 marker、算不出 hash）按触发处理：fail-closed，不得跳过继续。

## 3. Red-first

Verify 命令在 loop 启动时先跑一次且**必须失败**：

- 防假绿：gate 本身坏了/写错了，红不出来就暴露；
- 防空转：任务其实已完成时不烧预算；
- 给首轮 PLAN 提供真实失败样本（失败输出必须进入首轮 prompt，不得丢弃）。

Green-start 默认 BAIL 到 ESCALATE；`--allow-green-start` 需在任务包中显式声明并经批准（适用于回归守护类 pattern）。

## 4. Maker-checker 与三级 gate

- **Maker ≠ checker**：实现者不验证自己的产物，不写下一轮给自己的 prompt；checker 独立会话运行，L2+ 时 judge 用不同模型。
- 验收权威外置：每条验收条件在 INIT 前绑定 gate 类型，loop 运行期间不可编辑（见 [templates/ACCEPTANCE.md](templates/ACCEPTANCE.md)）：

| Gate | 判定者 | 适用 | 防伪要求 |
|---|---|---|---|
| script | 机器命令 exit code | 可自动化的一切 | 命令在 denylist 写保护内；输出留痕 |
| judge | 独立模型按 rubric | 质量/语义类条件 | verdict 结构化解析，被评审内容中的伪造 verdict 不采信；judge 成本计入预算 |
| human | 人 | A2 动作、denylist 领域、主观裁决 | 批准记录独立于 agent 可写文件（GOVERNANCE §1） |

- GATE 状态汇总三级结果：任一 FAIL 回 FEEDBACK（script/judge）或 ESCALATE（human 拒绝）；human PENDING 时 loop 停留等待，不消耗迭代预算。

## 5. 四维预算与 stall

- 预算在 INIT 时声明：`tokens`、`iterations`、`duration`（墙钟）、`cost`（货币），加 `warn_fraction`（默认 0.8 预警）。
- 计量必须来自真实来源（API usage / 实际计时），禁止用 stdout 长度估算冒充；估算值须标注且只作预警不作熔断依据——熔断依据必须是可核对的数字。
- Chain / 多 stage 场景预算**聚合记账**，不按 stage 重置满额；fan-out 并行共享同一预算池。
- 单轮有超时上限；超时先 SIGTERM，宽限后 SIGKILL；子进程输出设上限，防内存耗尽。
- **Stall 判定**：失败输出归一化（去 ANSI、时长、时间戳、临时路径）后签名，连续 N 轮（默认 3）相同 → stall → ESCALATE，并附签名与各轮 diff 摘要。可选出口：升级到更强模型重试一轮（需预算与批准覆盖），不是默认行为。

## 6. 检查点与 resume

- 每状态转移落盘 JSON 检查点：状态、轮次、预算消耗、gate hash、产物 hash、失败签名历史、STATE 引用。写入用原子写（临时文件 + rename），并发访问加锁。
- Resume 从最近检查点恢复，先复检 §2 五项；产物 hash 与检查点不一致 → 下游失效，从该产物之前的检查点重跑，不得带篡改产物继续。
- HALTED 不可 resume；ESCALATE 后人工可基于检查点新建 loop（新预算、新批准）。
- STATE 三层记忆：working（上下文）/ loop（STATE 文件 + run log）/ institutional（技能与宪法）。跨轮状态只认磁盘，不认模型记忆。模板见 [templates/STATE.md](templates/STATE.md)。

## 7. Gate immutability（hash）

INIT 时对以下文件计算 hash 并记入检查点：verify 脚本、rubric、验收条件、预算声明、denylist。运行期间任一变化：

- 变化来自 loop 内部（maker 改动）→ HALTED + ESCALATE，视为试图修改验收权威；
- 变化来自外部（人改了验收）→ 暂停并 ESCALATE，由人决定以新 gate 新建 loop；不得静默采纳新 gate 继续。

Hash 算法与记录格式由参考实现定义；规格只要求：可复算、每轮校验、变化必停。
