# PR / MR 规则

PR/MR 是交付说明，不是事后流水账。

## 术语

| 通用概念 | GitHub | GitLab |
| --- | --- | --- |
| change request | Pull Request / PR | Merge Request / MR |
| review request | reviewer | reviewer |
| assignee | assignee | assignee |
| CI | GitHub Actions | GitLab Pipeline |

## 创建前确认

1. 当前分支。
2. 目标分支。
3. title。
4. description。
5. assignee。
6. reviewer。
7. 是否 squash。
8. 是否删除源分支。
9. 是否使用自动关闭 Issue 的 closing keyword。
10. 验证结果。

## 描述结构

```markdown
## 摘要

## 关联 Issue

## 变更内容

## 校验结果

## 风险和回滚

## 截图或日志

## Agent 反馈
```

## 类型化模板

- 功能：使用 `templates/pr-description-feature.md`。
- Bug 修复：使用 `templates/pr-description-bugfix.md`。
- 重构：使用 `templates/pr-description-refactor.md`。
- 类型不明确或项目需要统一格式：使用 `templates/pr-mr-description.md`。

## 自动关闭 Issue

如果 PR/MR 合并后应自动关闭关联 Issue，必须在描述里加入平台支持的 closing keyword（关闭关键字）。

推荐统一写法：

```text
Closes #123
```

适用规则：

- GitHub PR：`Closes #123`、`Fixes #123`、`Resolves #123` 会在 PR merge 后关闭同仓库 Issue。
- GitLab MR：`Closes #123`、`Fixes #123`、`Resolves #123` 会在 MR merge 后关闭同项目 Issue。
- 跨仓库 / 跨项目引用时，使用完整引用，例如 GitHub `owner/repo#123`，GitLab `group/project#123`。
- 如果用户只想“关联但不关闭”，写普通链接或 `Related to #123`，不要写 closing keyword。
- 创建 PR/MR 前要向用户确认是否自动关闭 Issue，避免误关仍需跟进的需求。

## Review 反馈处理

- 先分类：bug、测试缺口、可维护性、风格、需求变更。
- 只修和反馈相关的内容。
- 修完后重新跑相关验证。
- 回复时说明修复点和验证结果。
