# STATE — <项目/loop 名>

> 模板：三层记忆的 loop 层。跨轮/跨会话状态只认本文件，不认模型记忆（见 [LOOP-PROTOCOL.md](../LOOP-PROTOCOL.md) §6）。

- 更新时间：<YYYY-MM-DD HH:MM>
- 状态：init / running / paused / escalate / halted / done
- rigor / approval 上限：L<..> / A<..>

## 目标
<当前目标一句话 + 验收引用>

## 进度
- iteration：<n> / <上限>
- 预算消耗：tokens <..> / cost <..> / duration <..>（真实计量，估算须标注）
- 最近检查点：<路径 + 产物 hash>

## 已完成（附证据定位）
- <事项> — <证据路径/命令>

## 下一步
1. <...>

## Lessons（结构化，见 LESSON.md）
- <lesson id 列表>

## Escalations / 待人工裁决
- <事项 + 需要的批准>

## Denylist 追加
- <项目特有禁区；删除需人工批准>
