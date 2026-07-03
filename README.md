# DevLoop Skill

DevLoop Skill 是一个面向 Codex、Claude Code 等 AI 编程 Agent 的生产级开发工作流 Skill。

它的目标很简单：把“一句话需求”变成可追踪、可验证、可回滚的 Issue -> Branch -> Implementation -> Validation -> PR/MR 流程。

## 解决什么问题

很多 AI Coding Agent 很容易“一把梭”：需求还没问清，就开始改代码；测试没跑完，就准备提交；PR 描述和验收标准事后再补。DevLoop Skill 把这些生产流程写成 Agent 可执行的门禁。

它尤其适合：

- 需求拆解和 Issue 草稿。
- GitHub Issue / PR 工作流。
- GitLab Issue / MR 工作流。
- 基于 Issue 的分支开发。
- 提交前验证清单。
- Review 反馈和 CI 失败修复。

## 核心优势

- **交互式需求拆解**：需求不清时先问 1-3 个关键问题，沉淀成可验收的需求卡。
- **内置模板**：Issue、实现计划、验证记录、PR/MR 描述都有固定模板，减少临场发挥。
- **阶段门禁**：Issue、分支、实现、验证、commit、push、PR/MR 分阶段推进，避免 Agent 越权操作。
- **GitHub / GitLab 双支持**：GitHub 用 `gh`，GitLab 用 `glab`，同一套方法适配两类仓库。
- **自动关闭 Issue**：PR/MR 描述默认预留 closing keyword，合并后可自动关闭关联 Issue。
- **确认优先**：任何远程状态变更都必须先让用户确认。
- **聚焦交付**：只覆盖 SCM 开发流程，不扩展到个人效率或协作分析场景。

## 和常见 Spec-Driven / Issue-Driven 项目的区别

DevLoop Skill 借鉴了 Spec-Driven Development 常见的 Requirements -> Design -> Tasks -> Implementation 思路，但更偏日常工程落地：

- 不要求引入一整套新平台。
- 不绑定某个 IDE 或 MCP 服务。
- 不把 Agent 变成完全自动驾驶，而是保留人类确认关口。
- 更强调 GitLab/GitHub 的真实 Issue、PR/MR、CI 和 Review 链路。
- 模板和规则都放在 Skill 内，方便直接复制安装。

## 安装

```bash
git clone <your-repo-url> devloop-skill
mkdir -p ~/.codex/skills
ln -s "$(pwd)/devloop-skill/skills/devloop-skill" ~/.codex/skills/devloop-skill
```

确保本机至少安装其中一个 SCM CLI：

```bash
gh --version     # GitHub
glab --version   # GitLab
```

## 使用示例

```text
用 devloop-skill 帮我把这个需求拆成 GitLab issue：用户希望导出诊断报告。
```

```text
基于 #42 做一个实现计划，先不要改代码。
```

```text
检查当前改动，按 devloop-skill 的验证规则准备 PR 描述。
```

## 项目结构

```text
devloop-skill/
├── README.md
├── LICENSE
├── skills/
│   └── devloop-skill/
│       ├── SKILL.md
│       ├── references/
│       ├── scripts/
│       └── templates/
└── tests/
```

## 路线图

- 增强 GitLab MR 模板和 Review 评论处理。
- 增加更多团队级模板：风险评估、回滚计划、灰度发布检查。
- 增加轻量测试，确保模板变量和 Skill frontmatter 长期有效。
