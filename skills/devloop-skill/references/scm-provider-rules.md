# SCM Provider 规则

SCM 是 Source Code Management（源码协作平台）。DevLoop Skill 支持 GitHub 和 GitLab。

## Provider 选择

- 仓库 remote 包含 `github.com`：使用 GitHub / `gh`。
- 仓库 remote 包含 GitLab 域名：使用 GitLab / `glab`。
- 用户显式指定 GitHub / GitLab：按用户指定。
- 不确定时，先读取 `git remote -v`，不要猜。

## 统一模型

Provider 层把 GitHub PR 和 GitLab MR 统一为 change request。

```python
Issue(id, number, title, state, labels, assignees, author, url, updated_at, body, repo)
ChangeRequest(id, number, title, state, assignees, reviewers, author, url, updated_at, source_branch, target_branch, body, repo)
ReviewStatus(kind, state, url, updated_at)
```

## GitHub

- CLI：`gh`
- Auth：`gh auth status`
- Issue list：`gh issue list --json ...`
- Issue view：`gh issue view <number> --json ...`
- Issue search：`gh issue list --search <query> --json ...`
- Issue create：`gh issue create --title --body-file --label --assignee`
- PR list：`gh pr list --json ...`
- PR create：`gh pr create --title --body-file --base --head`

## GitLab

- CLI：`glab`
- Auth：`glab auth status --hostname <host>`
- Issue list：`glab issue list --output json`
- Issue view：`glab issue view <iid> --output json`
- Issue search：`glab issue list --search <query> --output json`
- Issue create：`glab issue create --title --description --label --assignee`
- MR list：`glab mr list --output json`
- MR create：`glab mr create --title --description-file --target-branch --source-branch`

## 脚本边界

- Provider 代码不向用户提问。
- 用户交互留在 Skill 层。
- 所有 create 操作必须支持 dry-run。
- 非 dry-run 写操作必须由 Skill 层先获得用户明确确认。
- Provider 不创造 Issue / PR / MR 内容，只执行已确认输入。

## 失败处理

- CLI 未安装：进入本地草稿模式，继续提供需求卡、Issue 草稿、实现计划、验证记录和 PR/MR 描述；不要尝试远程创建或 push。
- 未登录：提示用户运行 `gh auth login` 或 `glab auth login`。
- 权限不足：不要重试危险操作，输出可复制的命令和草稿。
- 网络失败：保留本地草稿，说明远程操作未完成。

## 本地草稿模式

本地草稿模式适用于没有配置 `gh` / `glab` 的用户。

允许：

- 需求访谈。
- 生成 Issue 草稿。
- 生成实现计划。
- 生成验证记录。
- 生成 PR/MR 描述。
- 输出用户可手动复制到 GitHub/GitLab 的命令。

禁止：

- 假装已经创建远程 Issue。
- 假装已经 push。
- 假装已经创建 PR/MR。
- 跳过用户确认。
