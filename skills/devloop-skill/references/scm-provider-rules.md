# SCM Provider 规则

SCM 是 Source Code Management（源码协作平台）。DevLoop Skill 默认支持 GitHub 和 GitLab。

## Provider 选择

- 仓库 remote 包含 `github.com`：使用 `gh`。
- 仓库 remote 包含 GitLab 域名：使用 `glab`。
- 用户显式指定 GitHub / GitLab：按用户指定。
- 不确定时，先读取 `git remote -v`，不要猜。

## GitHub 常用命令

```bash
gh repo view --json nameWithOwner,url,defaultBranchRef
gh issue list --state all --search "<keywords>" --limit 20
gh issue view <number>
gh issue create --title "<title>" --body-file <file>
gh pr create --base <base> --head <branch> --title "<title>" --body-file <file>
```

## GitLab 常用命令

```bash
glab repo view
glab issue list --all --search "<keywords>"
glab issue view <number>
glab issue create --title "<title>" --description "$(cat <file>)"
glab mr create --source-branch <branch> --target-branch <base> --title "<title>" --description "$(cat <file>)"
```

## 失败处理

- CLI 未安装：告诉用户需要安装 `gh` 或 `glab`，并继续提供草稿。
- 未登录：提示用户运行 `gh auth login` 或 `glab auth login`。
- 权限不足：不要重试危险操作，输出可复制的命令和草稿。
- 网络失败：保留本地草稿，说明远程操作未完成。

## 安全边界

远程写操作都需要用户确认，包括：

- 创建或编辑 Issue。
- 创建或编辑 PR/MR。
- 设置 label、assignee、reviewer、milestone。
- 关闭 Issue/PR/MR。
- push 分支。

