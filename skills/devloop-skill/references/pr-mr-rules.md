# PR / MR 规则

PR/MR 是交付说明，不是事后流水账。

## 创建前

1. 确认当前分支。
2. 确认目标分支。
3. 检查未提交改动。
4. 汇总验证结果。
5. 草拟 PR/MR 描述。
6. 用户确认后 push 和创建 PR/MR。

## 描述结构

```markdown
## 背景

## 改动

## 验证

## 风险与回滚

## 关联 Issue

Closes #<issue-number>
```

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
