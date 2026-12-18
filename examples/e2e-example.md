# 示例：为内部工具加「导出报表」功能（虚构示例）

> **本文是虚构示例**，用于演示 [E2E-WORKFLOW.md](../E2E-WORKFLOW.md) 八阶段如何走通；其中项目、数字、命令输出均为示意，不代表真实任务或实测结果。真实任务中数字必须绑定来源（见 [GOVERNANCE.md](../GOVERNANCE.md) §2.2）。

任务：给内部数据工具加 CSV 导出，含权限校验。定级：触及权限面 → rigor L2（权限子任务 L3 + 人工门），approval 上限 A2（发布）。

## 阶段 1 需求
- director 用 [idea-refine](../skills/idea-refine/SKILL.md) 澄清：导出范围、行数上限、谁能导出。
- 产出 PRD（[templates/PRD.md](../templates/PRD.md)）+ registry：R-001 导出 CSV、R-002 无权限用户被拒、R-003 大结果集分页导出。
- 门：范围与非目标（不做 Excel、不做定时导出）经人工确认。

## 阶段 2 架构
- architect 写 ADR：导出走流式生成 + 临时文件，权限在服务端校验；invariant「导出接口必须先鉴权后查数」落盘。
- 门：judge 评审 ADR 通过；权限 invariant 与 denylist 对齐。

## 阶段 3 分解
- 任务图：T1 导出接口、T2 权限校验、T3 前端按钮与状态；T1/T3 可并行，T2 先行。
- 每任务 acceptance（[templates/ACCEPTANCE.md](../templates/ACCEPTANCE.md)）：R-002 绑 script gate（越权用例），R-001 绑 script（样本导出比对），体验项绑 judge。
- 门：并行预算预估经人工批准（A2 花钱面）。

## 阶段 4 并行实现
- 两个 implementer 在隔离目录按 [feature-loop](../patterns/feature-loop.md) 推进：red-first（越权用例先红）、切片实现、每片留 gate 证据。
- 交接用 [templates/HANDOFF.md](../templates/HANDOFF.md)：产物 hash + 命令/exit code。

## 阶段 5 验证
- checker 独立跑 [qa-gate](../skills/qa-gate/SKILL.md)：全量测试、关键 20% 清单（空结果、超限、并发导出）、越权用例。
- 一次 BLOCK：超限时未截断提示；退回 T1 修复后复验通过。证据包落盘。

## 阶段 6 评审
- [review-loop](../patterns/review-loop.md)：code-review 与 security-reviewer 并行审查，judge 合并给出 GO + 1 条 SHOULD（日志补导出人字段），已修复。

## 阶段 7 发布
- release-manager 汇总 [templates/RELEASE-CHECKLIST.md](../templates/RELEASE-CHECKLIST.md)：回滚预案为回退上一版本镜像。
- 人工批准（A2，绑定版本与环境）后发布，冒烟验证导出与越权拒绝均符合预期，记录落盘。

## 阶段 8 复盘
- lesson：category=evidence——「超限截断」最初无验收条目，靠 qa-gate 关键清单才发现；proposed_rule：「导出类功能验收必须含上限行为条目」。
- librarian 计数为第 1 次，进提案池等待同类第二次或人工提前晋升（见 [RSI.md](../RSI.md)）。
