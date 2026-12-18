# BCH Reference Implementation（参考实现）

零依赖 Python 标准库参考骨架，把 Bonin Code Harness 的 loop 协议机制做成
**可执行、可测**的代码，而不是文档口号。所有代码为本项目新写。

> **限制声明**：这是参考骨架，不是生产引擎。没有真正的沙箱（只有 argv
> 执行 + 环境变量白名单 + cwd 限定 + 超时）、没有分布式状态、没有真实的
> token/cost 计量（由调用方上报，demo 中为标注 `simulated=True` 的模拟值）、
> 没有模型调用。生产使用前需在其外层补齐隔离、凭据管理与审计。

## 运行

```bash
cd reference/
python3 -m unittest discover -s tests -v   # 49 个测试
python3 demo.py                            # 端到端演示（临时目录）
```

要求 Python 3.9+，无第三方依赖，不联网、不花钱。

## 文件

| 文件 | 内容 |
|---|---|
| `harness.py` | 全部机制实现（单文件，标准库） |
| `tests/test_harness.py` | unittest，每条机制正/反例 |
| `demo.py` | red-first → 两轮修复 → gate → DONE + kill/budget/篡改拦截 |

## 机制与 LOOP-PROTOCOL.md 的对应

状态机：`INIT → RED_PROOF → PLAN → ACT → VERIFY → GATE → DONE`，
`VERIFY` 失败走 `FAIL → FEEDBACK → ACT` 回环；stall/预算耗尽进
`STALL → ESCALATE`；kill switch / gate 篡改进 `HALTED`。

| LOOP-PROTOCOL 机制 | 实现（`harness.py`） | 强制方式 |
|---|---|---|
| Red-first | `Harness.red_proof()` | verify 先跑必须失败；green-start 抛 `RedFirstError` 拒绝，override 必须给理由并记录 |
| 四维预算 | `Budget` + `check_budget(phase)` | iterations/duration/tokens/cost 轮前+轮后硬检查；≥80% 预警记录；超顶 `ESCALATE`；新一轮 ACT 在到顶时被 pre-act 检查拦截（最后一轮仍可 verify/finish）；每轮计量记录，模拟值标注 `simulated` |
| Kill switch | `check_kill_switch()` | 每轮真读 marker 文件：per-loop `<workdir>/.bch/PAUSE` 与可选 global marker，存在即 `HALTED` |
| Gate immutability | `gate_files` 登记 + `check_gate_integrity()` | verify/acceptance 文件 SHA-256 登记，每轮校验，篡改/缺失即 `HALTED`；resume 时恢复原始登记 hash |
| Denylist | `match_denylist()` + `act(changed_files=...)` | glob 匹配变更清单，命中强制 human gate + rigor 升 L3，proxy 不能通过 |
| Human gate | `request_gate/approve_gate/reject_gate` | `PENDING/APPROVED/REJECTED`；批准记录含批准人/时间/范围/`proxy` 标记；demo proxy（`proxy=True`）不能通过 A2 门；未批准不能 `DONE` |
| 检查点/resume | `checkpoint()` / `resume()` / `register_artifact()` | 每状态原子落盘 JSON（tmp + `os.replace`）；`Harness(..., resume=True)` 重载；产物 hash 有效的已完成阶段可跳过（`should_skip`），篡改失效该阶段及全部下游并回退状态 |
| Stall signature | `normalize_output()` / `stall_signature()` | 去 ANSI/时间戳/时长/十六进制地址后哈希；连续相同 N 次（默认 3）判 `STALL → ESCALATE` |
| Evidence | `add_claim()` / `check_evidence()` / `scan_numeric_claims()` | supported 需 verified source、waived 需 note、pending 阻断 DONE；正则扫描百分比/数字宣称，未绑定来源阻断 DONE |
| Lessons / RSI | `record_lesson()` / `decide_proposal()` | 结构化记录 + 同类计数；≥2 次生成晋升提案（`PENDING`）；proxy 不能批准；**绝不自动写入技能文件**，批准也只是标记，落地是独立的人工步骤 |
| Adaptive rigor | `compute_rigor(capability, risk, ...)` | 能力×风险矩阵 L0–L3；高风险、payments/auth/prod 标签、denylist 命中强制 L3（风险覆盖能力） |
| Maker-checker | `act(actor=...)` / `verify(checker_actor=...)` | actor id 相同抛 `MakerCheckerError`，verify 不执行 |
| 安全执行 | `run_command()` / `sanitized_env()` | subprocess 参数数组、`shell=False`、字符串命令直接拒绝；超时；环境变量白名单且剔除 `*KEY*/*SECRET*/*TOKEN*/*PASSWORD*/*CREDENTIAL*/*AUTH*`；cwd 限定在 workdir 内 |

## 最小用法

```python
from harness import Harness, Budget

h = Harness("workdir",
            verify_cmd=["python3", "verify.py"],   # argv，不是 shell 字符串
            gate_files=["verify.py"],              # hash 登记，防篡改
            denylist=["**/auth/**", ".env*"],
            budget=Budget(max_iterations=5, max_tokens=50_000,
                          max_cost_usd=1.0),
            approval_level="A1",                   # A2 = 外部/不可逆
            model_capability="weak", risk="medium")
h.red_proof(checker_actor="checker")               # 必须先失败
h.plan("修复方案")
h.act(actor="maker", cmd=["python3", "fix.py"],
      changed_files=["solution.txt"],
      tokens=800, cost_usd=0.01, simulated=True)   # 计量由调用方上报
h.verify(checker_actor="checker")                  # maker != checker
h.approve_gate("bonin", "本地修复范围")              # 真人批准；proxy 须标注
h.done()
```

## 已知限制

- `act(fn=...)` 回调形式供 demo/测试在进程内改文件；真实场景应使用
  `cmd=[...]` argv 形式并在隔离环境（worktree/容器）中运行。
- 预算 duration 同时计入墙钟时间与上报时长，可能略有重叠计数（偏保守）。
- 检查点是单机 JSON 文件，无并发锁；多 loop 并行需外层协调。
- Denylist 依赖调用方如实上报 `changed_files`；生产版应改由 diff 生成。
- Evidence 的 source 真实性由登记方负责，harness 只强制结构与绑定关系。
