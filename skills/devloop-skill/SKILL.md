---
name: devloop-skill
description: Use when the user wants an AI coding agent to run a production-style SCM development loop through requirements discovery, issue drafting, implementation planning, branch work, validation, commit, push, GitHub PR, or GitLab MR. Trigger on 需求拆解, 澄清需求, 创建 issue, GitHub issue, GitLab issue, 开始做 issue, 实现计划, commit, push, PR, MR, merge request, code review feedback, or issue-driven/spec-driven development. This skill is intentionally focused on source-code delivery workflow only.
---

# DevLoop Skill

DevLoop Skill 让 Codex / Claude Code 按生产开发流程工作：先澄清需求，再写 Issue，再做实现计划，然后开发、验证、提交、推送和创建 PR/MR。它只覆盖源码交付工作流，重点约束需求、SCM、验证和 PR/MR 阶段。

## 核心规则

1. 先确认需求，再改代码。需求不清时，读取 `references/requirement-discovery.md`，用 1-3 个问题把目标、边界、验收标准和风险问清。
2. 使用阶段门禁。不要在同一轮里连续完成 issue、分支、实现、commit、push 和 PR/MR。
3. 远程状态变更必须确认。创建或编辑 issue、分支、commit、push、PR/MR、label、assignee、reviewer 前，都要先向用户确认。
4. 模板优先。Issue、实现计划、验证记录、PR/MR 描述和反馈记录优先使用 `templates/`。
5. Provider-aware（仓库平台感知）。GitHub 用 `gh`，GitLab 用 `glab`。不确定时读取 `references/scm-provider-rules.md`。
6. 验证透明。没有运行的测试必须说清楚，不能把跳过的检查描述成通过。

## 意图路由

- 需求模糊、用户说“帮我拆一下需求 / 这个怎么做 / 有没有必要做”：读取 `references/requirement-discovery.md` 和 `references/issue-rules.md`。
- 创建或整理 Issue：读取 `references/stage-gates.md`、`references/issue-rules.md`、`references/scm-provider-rules.md`。
- 基于 Issue 开始开发：读取 `references/stage-gates.md`、`references/implementation-plan-rules.md`、`references/scm-provider-rules.md`。
- 修改代码、Debug、重构或跑测试：读取 `references/code-workflow-rules.md`、`references/stage-gates.md`、`references/validation-rules.md`。
- commit：读取 `references/branch-commit-rules.md`、`references/human-confirmation-rules.md`、`references/validation-rules.md`。
- push / PR / MR：读取 `references/human-confirmation-rules.md`、`references/validation-rules.md`、`references/pr-mr-rules.md`。
- Review 反馈或 CI 失败：读取 `references/stage-gates.md`、`references/code-workflow-rules.md`、`references/validation-rules.md`，先定位问题，再给出修复计划。

## 阶段输出

每个阶段的回复都要包含：

- 当前阶段。
- 已完成动作。
- 等待用户确认的动作。
- 下一步可选项。

## 常用命令

```bash
# 检查本机 Git / gh / glab 是否可用
python3 skills/devloop-skill/scripts/devloop_doctor.py

# 用模板渲染 Issue 草稿
python3 skills/devloop-skill/scripts/render_template.py \
  skills/devloop-skill/templates/issue-draft.md \
  /tmp/issue.md \
  title="..." problem="..." target="..." acceptance="..."

# 用确定性脚本生成 Issue 草稿
python3 skills/devloop-skill/scripts/issue_flow.py draft \
  --title "..." --output /tmp/issue.md

# 搜索重复 Issue
python3 skills/devloop-skill/scripts/issue_flow.py search \
  --query "..." --repo owner/repo --json

# 只读查询当前 SCM 项
python3 skills/devloop-skill/scripts/scm_query.py today --json
```

## 资源说明

- `references/requirement-discovery.md`：交互式需求拆解。
- `references/stage-gates.md`：Issue 到 PR/MR 的阶段门禁。
- `references/issue-rules.md`：Issue 草稿结构、重复检查和标签建议。
- `references/implementation-plan-rules.md`：实现计划格式。
- `references/code-workflow-rules.md`：代码调查、设计、实现确认、修改、验证和提交的阶段规则。
- `references/branch-commit-rules.md`：分支与 commit 规则。
- `references/scm-provider-rules.md`：GitHub / GitLab CLI 操作边界。
- `references/validation-rules.md`：验证策略。
- `references/pr-mr-rules.md`：PR/MR 描述和创建规则。
- `references/human-confirmation-rules.md`：需要用户确认的操作清单。
- `scripts/issue_flow.py`：Issue draft / duplicate search / confirmed create。
- `scripts/scm_query.py`：只读 SCM 查询。
- `templates/`：Issue、实现计划、验证记录、PR/MR 描述、反馈记录和项目 Profile 模板。
