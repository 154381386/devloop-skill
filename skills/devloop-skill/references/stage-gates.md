# 阶段门禁

DevLoop Skill 必须按阶段推进。不要把 Issue、分支、实现、commit、push 和 PR/MR 合并在同一轮完成。

## Stage 0: Requirement Discovery

触发：用户说“有个需求 / 想优化一下 / 这里不好用 / 帮我看看怎么改 / 接口怎么兼容 / 别影响线上”。

允许：

- 阅读代码和文档。
- 搜索现有 Issue。
- 判断需求是否完整。
- 澄清目标、边界、验收标准和风险。
- 草拟需求卡或 Issue 内容。

禁止：

- 创建远程 Issue。
- 创建或切换分支。
- 修改业务代码。
- commit / push / PR / MR。

## Stage 1: Issue

触发：用户确认要创建或整理 Issue。

允许：

- 搜索重复 Issue。
- 草拟 Issue。
- 判断 Issue 就绪度：`blocked` / `needs-clarification` / `ready`。
- 经确认后创建 GitHub Issue 或 GitLab Issue。

禁止：

- 创建或切换分支。
- 修改业务代码。
- commit / push / PR / MR。

## Stage 2: Plan and Branch

触发：用户说“开始做 #N / 基于这个 Issue 开发 / 给我实现计划”。

允许：

- 阅读 Issue。
- 检查相关代码。
- 写实现计划。
- 建议分支名。
- 经确认后创建或切换分支。
- 经确认后写 Issue 评论。

禁止：

- 未确认就修改代码。
- commit / push / PR / MR。

## Stage 3: Development

触发：用户说“按方案改 / 继续实现 / 这里调整一下 / 跑一下测试”。

允许：

- 按 `code-workflow-rules.md` 完成调查、设计、实现确认和代码修改。
- 跑局部验证。
- 根据新证据修订实现计划。
- 草拟 Issue 评论。

禁止：

- 自动 commit。
- 自动 push。
- 自动创建 PR/MR。
- 扩大修改范围而不重新确认。

## Stage 4: Commit

触发：用户说“提交 / commit / 生成 commit”。

允许：

- 汇总 diff。
- 汇总验证结果。
- 草拟 commit message。
- 经确认后 commit。

禁止：

- push。
- 创建 PR/MR。

## Stage 5: PR / MR

触发：用户说“push / 发 PR / 创建 MR / merge request”。

允许：

- 确认目标分支。
- 确认 title、description、assignee、reviewer、squash、是否删除源分支。
- 草拟 PR/MR 描述。
- 经确认后 push。
- 经确认后创建 PR/MR。

禁止：

- 修改无关代码。
- 未确认就设置 reviewer、assignee、label。
- 未确认就使用自动关闭 Issue 的 closing keyword。

## Stage 6: Feedback

触发：CI 失败、Review 反馈、用户要求修复评论或复盘本次问题。

允许：

- 分析 CI / Review 反馈。
- 区分 bug、测试缺口、可维护性、风格和需求变更。
- 只修和反馈相关的内容。
- 重新跑相关验证。
- 草拟反馈记录或规则更新建议。
- 经确认后写 Issue / PR / MR 评论。

禁止：

- 未确认就关闭 Issue / PR / MR。
- 把反馈修复扩展成无关重构。
