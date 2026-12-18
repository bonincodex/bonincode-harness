# BCH E2E 试跑报告 — 数字宣称预检合入 autoaigc（2026-12-18）

## 结论：通过（本地合入范围）；发布阶段未执行（A2 未批准）

真实任务：把数字宣称预检（原型 `workspace/proactivity/numeric_claim_scan.py`，
2026-12-17）合入 autoaigc。按 BCH v0.1.0 E2E-WORKFLOW 八阶段执行并留痕。
rigor 定级 **L2**（全流程：red-first、maker-checker、证据登记）；批准等级
**A1**（本地可逆写）。批准依据：用户 2026-12-18 本次指令（步骤2 E2E 试跑）；
**不冒充用户逐项批准**，推送/发布（A2）不在授权内，未执行。

计量：墙钟约 16:12–16:14 UTC（基线测试 16:12:34Z 起，终测 16:13:44Z，
含读文档与写报告的实际跨度以会话为准，此处仅为命令时间戳锚点）；
迭代轮次 3（red → 实现 1 红 1 修 → checker 复核 3 修）；测试 30 → 43；
成本 $0（无付费 API、无推送）。

## 八阶段产物与门记录

任务指令的八阶段（需求/规格→架构→分解→red-first→实现→maker-checker→
证据→验收）与 BCH E2E 八阶段切分不同，下表按 BCH 阶段登记并标注映射
（此为摩擦点 F1）。

| BCH 阶段 | 产物 | 门记录 |
|---|---|---|
| 1 需求 | 需求登记：R1 扫描模块零依赖；R2 CLI 子命令最小侵入；R3 编造大纲 6 处全抓；R4 真实文章低误报；R5 全量测试绿；非目标：不推送、不硬拦人工门、不判真假 | 范围由用户指令给定（A1）；验收口径逐条可判定 |
| 2 架构 | ADR（内嵌本报告）：独立模块 `numeric_claims.py` + `scan-claims` 子命令；不改 core.py 人工门逻辑（gate 权威不动，先警告不硬拦，沿用原型报告建议）；scan-claims 在 `Project.load` 前特判，不需项目目录 | invariants：零依赖、不触 denylist（无 auth/密钥/发布配置）、不改既有命令行为 |
| 3 分解 | T1 测试先行 → T2 模块 → T3 CLI+导出 → T4 样本验证 → T5 复核修复 → T6 README+报告；每任务 acceptance 绑 script gate（unittest exit code / 样本扫描输出） | gate 均可机器判定 |
| 4 实现（red-first 在此） | 先写 `tests/test_numeric_claims.py`（10 tests），运行红：`ModuleNotFoundError: autoaigc.numeric_claims`（FAILED errors=1）→ 实现模块+CLI → 39/40，1 红（见下）→ 修复 → 40/40 | script gate：exit code 留痕 |
| 5 验证 | 全量 43 tests OK；真实样本：编造大纲 6 处（38%/92%/87%/1小时/75%/40%）全抓；`examples/first-real-post.md` 1 处（10 个，属实）；examples/ 其余 6 篇 0 处 | qa-gate PASS |
| 6 评审（maker-checker） | 同一 agent 换视角独立复核清单（独立性降级见 F2）：抓出 3 个真问题并修复+补 3 tests：① 千分位/大额数量 garbled 或漏检（`1,000 个`→`000 个`、`10000 元` 漏）；② 标题/列表整行跳过漏检标题宣称（`# 错误率38%`）；③ 未闭合代码围栏吞掉后文。另实现期抓出 ④ 版本号正则误吞「2.5 小时」（原型同病），改为 v 前缀或三段式 | judge 裁决：GO（本地合入）；必须修复项已清零 |
| 7 发布 | **未执行**：不推送 autoaigc、不改远程。回滚预案：删除新增 2 文件 + 还原 cli.py/__init__.py/README.md 三处增量（纯增量，无既有逻辑改动） | A2 人工批准缺失 → 按 GOVERNANCE §1 停在此门，属预期行为 |
| 8 复盘 | 本报告 + lessons 提案（下）；BCH 包内无 lessons/ 落盘目录（只有 templates/LESSON.md），按指令在报告中登记为提案，不自动改 BCH 核心 | librarian 计数：每条 occurrences=1，未达 ≥2 晋升线 |

## autoaigc 改动清单（全部本地，未推送）

- 新增 `src/autoaigc/numeric_claims.py`（sha256 601963b7…，修复后以文件为准）：
  `NumericClaim` dataclass、`scan_text`、`scan_file`；识别 percent /
  multiplier / quantity / ratio；跳过日期/版本号/front matter/代码块；
  标题列表只剥标记不整行跳过；重叠命中去重；零依赖。
- 新增 `tests/test_numeric_claims.py`：13 tests（检测、跳过规则、CLI
  JSON/退出码/免项目、checker 边界）。
- 修改 `src/autoaigc/cli.py`：新增 `scan-claims <files...> [--json]
  [--fail-on-claims]`；默认警告退出 0，`--fail-on-claims` 发现宣称退出 2
  （供脚本 gate）；文件不存在退出 1。最小侵入理由：不动 core.py 三道
  人工门与证据模型，预检先以独立子命令跑顺，硬拦集成另行提案。
- 修改 `src/autoaigc/__init__.py`：导出 `NumericClaim/scan_file/scan_text`。
- 修改 `README.md`：证据模型节下新增 scan-claims 用法。

## 证据登记（claim/source）

| claim | source | locator |
|---|---|---|
| 基线 30 tests OK | command-output | `PYTHONPATH=src python3 -m unittest discover -s tests`，2026-12-18T16:12:34Z，exit 0 |
| red-first 红已证明 | command-output | 新测试先行运行：ModuleNotFoundError，FAILED (errors=1) |
| 终测 43 tests OK（30+13） | command-output | 同上命令，16:13:44Z，exit 0，`Ran 43 tests in 4.620s OK` |
| 编造大纲 6 处全抓 | command-output | `python3 -m autoaigc scan-claims outputs/ollama-first-outline/artifacts/outline.md`：38%/92%/87%/1小时/75%/40% |
| 真实文章低误报 | command-output | first-real-post.md 1 处「10 个」；examples/ 其余 6 篇 0 处 |
| strict 退出码 | command-output | `--fail-on-claims` 编造大纲 exit 2；默认 exit 0；缺文件 exit 1 |
| 未推送/未花钱 | file + 过程记录 | 本次仅本地文件写与 unittest/CLI 本地运行；git 状态未变更（autoaigc 本地文件仍为 untracked，见 F5） |

已知局限（不宣称已解决）：中文数字未覆盖；英文无动词倍数（3x faster）
未覆盖；只找带数字宣称、不判真假；approve 时自动预检未集成（提案）。

## BCH 流程摩擦点与 lessons 提案（RSI 登记，occurrences=1，未晋升）

- **F1（design）阶段切分与真实任务口径不一致**：指令八阶段把 red-first、
  maker-checker、证据、验收单列，BCH 把 red-first 放阶段 5/LOOP
  RED_PROOF、发布单列阶段 7。本地合入型任务的阶段 7 只能记「未执行」，
  报告需手工映射。proposed_rule：E2E-WORKFLOW 增加「本地合入」裁剪
  （阶段 7 改为合入记录+回滚预案，A2 发布另起任务）。scope：E2E-WORKFLOW.md。
- **F2（evidence）maker-checker 独立性在单 agent 下是宣称大于实现**：
  LOOP-PROTOCOL §4 要求 checker 独立会话、L2+ judge 不同模型；本次单
  subagent 自检仍抓出 3 个真问题，但「独立」不成立且无降级声明格式。
  proposed_rule：单 agent 执行时报告必须显式标注 checker 降级及补偿
  措施（边界用例清单/对抗样本），不得以 maker-checker 名义宣称独立复核。
  scope：LOOP-PROTOCOL.md / GOVERNANCE.md。
- **F3（tooling）lessons 无落盘位置**：RSI 要求结构化 lesson + librarian
  计数，但包内只有模板，无 lessons/ 目录与计数索引，提案只能散落在
  试跑报告里，下次计数无从查起。proposed_rule：建 `lessons/` + 索引文件，
  lesson 按 templates/LESSON.md 落盘并登记 occurrences。scope：包结构/RSI.md。
- **F4（budget）计量靠手工**：四维预算无声明模板实例、reference harness
  未参与本次执行，耗时/token 靠命令时间戳手工拼。proposed_rule：E2E
  任务包附预算声明模板，报告计量字段必填且注明来源（实测/估算）。
  scope：templates/ + E2E-WORKFLOW.md。
- **F5（tooling）基线无版本锚点**：autoaigc 本地 git 全部 untracked，
  diff/回滚证据只能靠文件 hash 与增量说明。proposed_rule：阶段 1 增加
  基线快照要求（关键文件 hash 清单或本地提交），无锚点时在报告标注。
  scope：E2E-WORKFLOW.md 阶段 1。

以上均为提案，未改 BCH 核心文件；晋升须同类 ≥2 次 + 人工批准（RSI §2）。

## 验收对照

R1–R5 全部满足（证据见上表）。遗留决策（交用户）：① autoaigc 是否推送
本次合入（A2）；② approve 自动预检/硬拦是否做；③ F1–F5 提案是否提前
晋升（RSI 允许人工提前，须注明理由）。
