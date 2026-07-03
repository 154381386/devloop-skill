# 阶段门禁

DevLoop Skill 必须按阶段推进。不要把多个远程状态变更合并在一轮完成。

## Stage 0: Requirement Discovery

触发：用户说“想做个需求 / 帮我拆一下 / 这个怎么设计 / 有没有必要做”。

允许：

- 阅读代码和文档。
- 澄清需求。
- 草拟需求卡。
- 草拟 Issue 内容。

禁止：

- 创建远程 Issue。
- 创建分支。
- 修改业务代码。

## Stage 1: Issue

触发：用户确认要创建 Issue。

允许：

- 搜索重复 Issue。
- 草拟 Issue。
- 经确认后创建 GitHub Issue 或 GitLab Issue。

禁止：

- 创建分支。
- 修改业务代码。
- commit / push / PR / MR。

## Stage 2: Plan and Branch

触发：用户说“开始做 #N / 基于这个 Issue 开发 / 给我实现计划”。

允许：

- 阅读 Issue。
- 检查相关代码。
- 写实现计划。
- 经确认后创建或切换分支。

禁止：

- 未确认就修改代码。
- commit / push / PR / MR。

## Stage 3: Development

触发：用户说“按方案改 / 继续实现 / 跑测试”。

允许：

- 修改代码。
- 跑局部验证。
- 更新文档。
- 根据测试结果迭代。

禁止：

- 自动 commit。
- 自动 push。
- 自动创建 PR/MR。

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
- 草拟 PR/MR 描述。
- 经确认后 push。
- 经确认后创建 PR/MR。

禁止：

- 修改无关代码。
- 未确认就设置 reviewer、assignee、label。

## Stage 6: Feedback

触发：CI 失败、Review 反馈、用户要求修复评论。

允许：

- 分析失败原因。
- 修复相关问题。
- 跑验证。
- 草拟回复或更新 PR/MR。

禁止：

- 未确认就关闭 Issue/PR/MR。

