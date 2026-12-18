# RSI — 有门的自改进闭环

RSI（recursive self-improvement）在 BCH 中不是「loop 自己改自己」，而是一条**有人工门、可回归、可回滚**的改进流水线：系统负责发现与提案，人负责批准，回归集负责验证。无门自改核心属 A3 禁止（见 [GOVERNANCE.md](GOVERNANCE.md) §1、[ARCHITECTURE.md](ARCHITECTURE.md) §3）。

## 1. Lessons 结构化

每次任务结束（无论成败）由执行者或 librarian 角色（[agents/librarian.md](agents/librarian.md)）用 [templates/LESSON.md](templates/LESSON.md) 记录 lesson，必填字段：

- `id`、`date`、`task`（任务标识）、`category`（受控词表：evidence / approval / budget / context / tooling / design / security / other）；
- `observation`：发生了什么（事实，非评价）；`evidence`：支撑观察的命令/产物/日志定位；
- `root_cause`：归因（可标注「未确定」）；`proposed_rule`：建议沉淀的规则一句话；
- `scope`：该规则应作用于单个技能 / 宪法 / 模板 / 引擎；`occurrences`：同类计数（由 librarian 维护）。

自由文本 lessons（如散文式复盘）可以附带，但晋升计数只认结构化条目。没有 evidence 的 lesson 不计数——自改进的输入同样受证据模型约束。

## 2. 晋升规则：≥2 次 + 人工批准

1. 同一 `category` + 相近 `proposed_rule` 的 lesson 累计 **≥2 次**，librarian 提出晋升提案：合并后的规则文本、目标文件（技能/宪法/模板）、依据的 lesson id 列表、预期影响与风险。
2. 提案经**人工批准**后才写入目标文件；批准记录与 lesson id 互链，可追溯。
3. 单次 lesson 即使严重也只进提案池等待第二次出现或人工主动提前晋升（提前晋升需在批准记录中注明理由）——防止把偶发噪声写成宪法。
4. 只有人能删除已晋升规则或 lesson 记录；loop 与 agent 只能追加与提案。

## 3. 评估与回归集

- 每次晋升必须附带至少一个回归检查：能自动运行的用例优先（frontmatter 完整性、registry 与文件一致性、路由表一致性、gate hash 校验等），其次是人工核对清单。
- 回归集随晋升累积，只增不减（删除用例需人工批准并注明替代覆盖）。
- 晋升写入后立即跑回归集；失败则自动回滚本次写入并把失败记为新 lesson。
- 技能质量评估用可自动校验的检查（结构、触发式 description、链接有效、与 registry 一致），不用自评分——自评高分是原包审计明确否定的虚假背书。

## 4. 防退化门

- **写入前**：提案与现行规则做 diff 审查，检查冲突与重复；新规则与治理层冲突时以治理层为准，提案退回。
- **写入后**：回归集全绿 + 观察期（下一次同类任务）无新增同类 lesson，才视为晋升完成。
- **退化信号**：同类 lesson 在晋升后再次出现，说明规则无效或未被执行——触发复审：改规则、改执行机制（把文档规则升级为引擎检查），或撤销晋升。复审结论同样走人工批准。
- 版本化：技能与宪法文件带 version；晋升递增版本并记入 [CHANGELOG.md](CHANGELOG.md)，registry 同步更新（单一事实源）。

## 5. Skill-telemetry 隐私白名单

度量技能效果（prevented / missed、触发次数、gate 通过率）只允许记录白名单字段：

| 允许 | 禁止 |
|---|---|
| skill name、version、rigor、approval 等级 | 任务原文、prompt、输入/输出摘要 |
| 时间戳（到小时）、结果枚举（pass/fail/escalate） | session_id、用户标识、客户内容 |
| 预算消耗的聚合数字（tokens/cost 区间） | 文件路径中的个人信息、密钥、PII |
| lesson category 计数 | 任何自由文本字段 |

白名单外字段默认不记录；新增字段需人工批准并更新本表。留存策略：聚合数据长期保留，原始事件默认 90 天后删除（项目可在 STATE 中收紧，不得放宽到记录禁止字段）。详见 [skills/skill-telemetry/SKILL.md](skills/skill-telemetry/SKILL.md)。

## 6. 禁止无门自改核心

以下对象 loop 与 agent **永远不得自行修改**，只能经 §2 提案 + 人工批准：

- gate 文件（验收脚本、rubric）、预算上限、denylist、kill switch 语义；
- 本文件、[GOVERNANCE.md](GOVERNANCE.md)、[ARCHITECTURE.md](ARCHITECTURE.md) 的分级定义（宪法层）；
- registry.json 中他人的条目（自己的条目变更也需随晋升流程）；
- 回归集用例的删除或放宽。

引擎层对上述路径做 hash / diff 监控（见 [LOOP-PROTOCOL.md](LOOP-PROTOCOL.md) §7）：loop 运行期间这些文件变化即触发 hard kill 与 ESCALATE，而不是「顺手更新」。
