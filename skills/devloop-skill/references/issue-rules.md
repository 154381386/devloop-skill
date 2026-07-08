# Issue 规则

## 就绪度

- `blocked`：缺少目标或验收标准，无法进入开发。
- `needs-clarification`：目标存在，但范围、兼容性、风险或验证方式不清楚。
- `ready`：目标、验收标准、范围、验证方式和风险边界都清楚。

## 创建前检查

1. 明确仓库和平台：GitHub 或 GitLab。
2. 搜索重复 Issue。
3. 展示 Issue 草稿。
4. 确认标题、正文、标签、assignee、milestone。
5. 用户确认后再创建远程 Issue。

## Issue 结构

```markdown
# <标题>

## 背景

## 问题 / 需求

## 目标行为

## 非目标

## 兼容性要求

## 验收标准

## 影响范围

## 风险与回滚

## 参考信息
```

## 标签建议

创建 Issue 前确认三类标签：

- Category：`requirement` / `problem` / `bug`
- State：`open` / `doing` / `blocked` / `done`
- Priority：`P0` / `P1` / `P2` / `P3`

默认建议：

- 功能、体验、接口扩展：`requirement,open,P2`
- 迭代关键需求：`requirement,open,P1`
- 现有行为错误：`bug,open,P1`
- 严重生产事故：`bug,open,P0`
- 设计偏差或需要决策：`problem,open,P1`
- 被外部依赖阻塞：`problem,blocked,P1`

不要为了创建 Issue 强行新建标签，除非用户确认。

## 重复检查

搜索时使用：

- 标题名词。
- 接口、模块、页面名。
- 用户原始关键词。
- 当前用户关联的 open issues。

处理规则：

- 0 个结果：可扩大关键词、换词、创建新 Issue，或让用户提供编号。
- 1 个结果：展示编号、标题、标签、负责人、更新时间，询问是否复用。
- 多个结果：列出候选编号，让用户选择。

## 脚本化流程

Issue 内容由 Agent 按本规则生成。SCM 查询和创建用确定性脚本：

```bash
python3 skills/devloop-skill/scripts/issue_flow.py draft --title "<title>" --output /tmp/issue.md
python3 skills/devloop-skill/scripts/issue_flow.py search --query "<keywords>" --repo owner/repo --json
python3 skills/devloop-skill/scripts/issue_flow.py create --title "<title>" --body-file /tmp/issue.md --label requirement --label open --label P2 --dry-run
```

规则：

- 创建前必须搜索重复 Issue。
- 创建前必须展示生成正文和标签。
- `create` 默认 dry-run。
- 只有用户确认标题、正文、标签、仓库、assignee 和重复检查结果后，才能加 `--yes --duplicate-search-done`。
- 非 dry-run 创建必须包含一个 category、一个 state 和一个 priority 标签。
- 脚本层不创造 Issue 内容，只渲染传入字段或发送已确认的 body file。
