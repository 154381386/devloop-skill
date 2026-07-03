# Issue 规则

## 创建前检查

1. 明确仓库和平台：GitHub 或 GitLab。
2. 搜索重复 Issue。
3. 展示 Issue 草稿。
4. 确认标题、正文、标签、assignee、milestone。
5. 用户确认后再创建远程 Issue。

## Issue 结构

```markdown
# 标题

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

如果项目没有固定标签，按下面建议：

- 需求：`enhancement` 或 `requirement`
- 缺陷：`bug`
- 设计问题：`question` 或 `problem`
- 文档：`documentation`
- 优先级：`P0` / `P1` / `P2` / `P3`

不要为了创建 Issue 强行新建标签，除非用户确认。

## 重复检查命令

GitHub：

```bash
gh issue list --search "<keywords>" --state all --limit 20
```

GitLab：

```bash
glab issue list --search "<keywords>" --all
```

如果发现疑似重复 Issue，先让用户选择：复用、补充评论、关闭当前草稿，或继续创建新 Issue。

