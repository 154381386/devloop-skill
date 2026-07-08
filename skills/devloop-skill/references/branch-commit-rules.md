# Branch / Commit 规则

Branch 和 commit 是交付边界，不是临时操作。

## Branch

创建或切换分支前必须确认：

- 目标仓库。
- 基准分支。
- Issue 编号或来源。
- 分支名。
- 是否存在未提交改动。

默认分支命名：

```text
codex/issue-<number>-<short-slug>
```

如果项目已有规范，优先遵守项目规范。

禁止：

- 未确认就创建、切换或删除分支。
- 在用户未确认时处理 unrelated dirty files。
- 为了开始开发而自动 stash、reset 或 checkout 用户改动。

## Commit

commit 前必须汇总：

- 修改文件。
- 行为变化。
- 验证结果。
- 未运行检查。
- 已知风险。

commit message 默认格式：

```text
<type>: <short summary>
```

常用 type：

- `feat`
- `fix`
- `refactor`
- `test`
- `docs`
- `chore`

只有用户确认后才能执行 commit。

禁止：

- 未确认就 commit。
- 把未验证的内容写成已验证。
- 把 unrelated changes 一起提交。
- commit 后自动 push。
