# DevLoop Skill

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)
[![SCM](https://img.shields.io/badge/SCM-GitHub%20%2F%20GitLab-black.svg)](#scm-配置)

DevLoop Skill 是一个面向 AI Coding Agent 的源码交付工作流 Skill（可复用的 Agent 能力包）：把模糊需求拆成 Issue 草稿，再按 Issue -> 设计 -> 修改 -> 验证 -> PR/MR（Pull Request / Merge Request）描述的顺序推进。

它只覆盖源码交付流程。开源版重点提供需求澄清规则、阶段门禁、交付模板、GitHub/GitLab 只读查询，以及确认后的 Issue 创建脚本。

## 30 秒快速开始

```bash
git clone https://github.com/154381386/devloop-skill.git
cd devloop-skill

# 检查本机 git / gh / glab 是否可用
python3 skills/devloop-skill/scripts/devloop_doctor.py

# 安装到 Codex Skill 目录
mkdir -p ~/.codex/skills
ln -sfn "$(pwd)/skills/devloop-skill" ~/.codex/skills/devloop-skill
```

安装后，在 Codex 对话中直接说：

```text
用 devloop-skill 帮我把这个需求拆成 Issue 草稿：用户希望导出诊断报告。
```

如果使用的是其他支持 Agent Skills 的宿主，把 `skills/devloop-skill` 复制或链接到对应的 Skill 目录即可。

## 特性

- 需求澄清门禁：需求不清时先问 1-3 个关键问题，再整理目标、边界、验收标准和风险。
- Issue 草稿生成：支持模板渲染，也支持确定性脚本生成结构化 Issue。
- 实现计划模板：把 Issue、当前代码观察、方案设计、修改范围、校验计划和风险拆开写清楚。
- 验证记录模板：记录命令、工作目录、结果、摘要和后续动作，避免把未运行的检查说成已通过。
- PR/MR 描述模板：整理变更内容、关联 Issue、校验结果、风险回滚和证据材料。
- SCM（源码协作平台）适配：通过 `gh` / `glab` 查询 GitHub/GitLab Issue、PR/MR，并在用户确认后创建 Issue。
- 本地草稿模式：没有安装或登录 `gh` / `glab` 也可以生成需求卡、Issue 草稿、实现计划、验证记录和 PR/MR 描述。
- 人类确认边界：创建或编辑远程 Issue、分支、commit、push、PR/MR、label、assignee 前，都要求先确认。

## 适合场景

```text
用 devloop-skill 帮我把这个需求拆成 GitHub issue 草稿：用户希望导出诊断报告。
```

```text
基于 #42 做一个实现计划，先不要改代码。
```

```text
检查当前改动，按 devloop-skill 的验证规则准备 PR 描述。
```

```text
查一下我当前分配的 Issue 和 PR/MR。
```

## 安装

### 方式 1：克隆到本地再安装

```bash
git clone https://github.com/154381386/devloop-skill.git
cd devloop-skill

mkdir -p ~/.codex/skills
ln -sfn "$(pwd)/skills/devloop-skill" ~/.codex/skills/devloop-skill
```

### 方式 2：复制 Skill 目录

```bash
git clone https://github.com/154381386/devloop-skill.git
mkdir -p ~/.codex/skills/devloop-skill
cp -R devloop-skill/skills/devloop-skill/. ~/.codex/skills/devloop-skill/
```

### 验证安装

```bash
ls ~/.codex/skills/devloop-skill/SKILL.md
python3 skills/devloop-skill/scripts/devloop_doctor.py
```

`devloop_doctor.py` 会检查：

- `git`
- `gh`，用于 GitHub 工作流
- `glab`，用于 GitLab 工作流

## 本地草稿模式

没有安装或登录 `gh` / `glab` 也可以先用。此时 DevLoop Skill 只生成本地交付物，不会创建远程 Issue、push 分支或创建 PR/MR。

可用能力：

- 需求访谈
- 需求卡整理
- Issue 草稿
- 实现计划
- 验证记录
- PR/MR 描述
- 可复制的手动操作命令

Issue 草稿示例：

```bash
python3 skills/devloop-skill/scripts/issue_flow.py draft \
  --title "导出诊断报告" \
  --background "用户需要把诊断结论发给其他同事" \
  --problem "当前报告只能在页面查看" \
  --target "支持导出 Markdown 或 PDF" \
  --acceptance "能生成包含结论、证据和操作建议的报告" \
  --output /tmp/issue.md
```

也可以直接渲染模板：

```bash
python3 skills/devloop-skill/scripts/render_template.py \
  skills/devloop-skill/templates/issue-draft.md \
  /tmp/issue.md \
  title="导出诊断报告" \
  background="用户需要把诊断结论发给其他同事" \
  problem="当前报告只能在页面查看" \
  target="支持导出 Markdown 或 PDF" \
  non_goals="不做报告模板设计器" \
  compatibility="不影响现有页面查看流程" \
  acceptance="能生成包含结论、证据和操作建议的报告" \
  impact="报告生成、前端入口、导出权限" \
  risk="报告内容可能包含敏感信息，需要脱敏和权限控制" \
  references="用户反馈、现有诊断报告页面"
```

## SCM 配置

如果要查询 GitHub/GitLab，或在确认后创建 Issue，先安装并登录对应 CLI：

```bash
gh auth login      # GitHub
glab auth login    # GitLab
```

`issue_flow.py search/create` 和 `scm_query.py` 默认读取 `~/.devloop-skill/config.toml`：

```toml
[workspace]
work_dir = "/path/to/workspace"
repos = ["/path/to/repo"]

[scm]
provider = "github" # github or gitlab
host = "github.com"
default_repo = "owner/repo"

[scm.github]
cli = "gh"

[scm.gitlab]
cli = "glab"
```

常用命令：

```bash
# 搜索重复 Issue
python3 skills/devloop-skill/scripts/issue_flow.py search \
  --query "export report" --repo owner/repo --json

# 创建 Issue 默认 dry-run（预演模式），不会真的写远程
python3 skills/devloop-skill/scripts/issue_flow.py create \
  --title "导出诊断报告" \
  --body-file /tmp/issue.md \
  --label requirement --label open --label P2

# 用户确认仓库、正文、标签和重复检查后，再真实创建
python3 skills/devloop-skill/scripts/issue_flow.py create \
  --title "导出诊断报告" \
  --body-file /tmp/issue.md \
  --label requirement --label open --label P2 \
  --duplicate-search-done --yes

# 只读查询当前 Issue 和 PR/MR
python3 skills/devloop-skill/scripts/scm_query.py today --json
```

## 工作原理

DevLoop Skill 的核心不是让 Agent 自动越过流程，而是把交付动作拆成可确认的阶段：

1. `SKILL.md` 负责意图路由和阶段规则。
2. `references/` 存放需求澄清、阶段门禁、代码工作流、SCM、验证和 PR/MR 规则。
3. `templates/` 存放 Issue、实现计划、验证记录和 PR/MR 描述模板。
4. `scripts/` 提供可重复执行的本地脚本，减少 Agent 临场拼命令。
5. `src/devloop_workflow/scm/` 封装 GitHub/GitLab provider，统一 Issue 和 change request 的只读模型。

默认策略：

- 需求不清先问问题。
- 写操作默认 dry-run（预演模式）。
- 远程状态变更必须先确认。
- 没跑的测试必须说明，不能写成已通过。
- CLI 不可用时保留本地草稿，不假装远程操作成功。

## 示例效果

下面是一个复杂需求被整理成 Issue 的示例。它展示了 DevLoop Skill 关注的几个重点：背景、问题、目标行为、非目标、兼容性、验收标准、影响范围、风险与回滚。

![完整会话级上下文压缩 Issue 示例](docs/images/session-context-issue-example.jpg)

## 项目结构

```text
devloop-skill/
├── README.md
├── LICENSE
├── docs/
│   └── images/
├── skills/
│   └── devloop-skill/
│       ├── SKILL.md
│       ├── agents/
│       ├── references/
│       ├── scripts/
│       ├── src/
│       └── templates/
├── tests/
└── pyproject.toml
```

## 路线图

- 增强 GitLab MR 模板和 Review 反馈整理。
- 增加更多团队级模板：风险评估、回滚计划、灰度发布检查。
- 增加轻量测试，确保模板变量、Skill frontmatter 和脚本入口长期有效。

## License

MIT

## 友情链接

- [LINUX DO](https://linux.do) - 真诚、友善、充满活力的技术社区，本项目认可并推荐。
