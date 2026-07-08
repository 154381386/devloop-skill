# 人类确认规则

## 必须确认

- 创建 Issue。
- 编辑 Issue label、assignee、state、description、milestone。
- 写 Issue / PR / MR 评论。
- 创建、切换或删除分支。
- 修改业务代码、配置、CI、数据库 schema、依赖或生成代码。
- 运行长时间命令、外部服务命令或有副作用的命令。
- commit。
- push。
- 创建、编辑、关闭 PR/MR。
- 设置 PR/MR target branch、label、assignee、reviewer、squash、delete source branch。
- 执行破坏性命令。

## 可以直接做

- 读文件。
- 搜索代码。
- 查看 Issue / PR / MR。
- 生成草稿。
- dry-run。
- 运行只读检查。

## 确认格式

确认前要说清：

- 将执行什么操作。
- 作用在哪个仓库、分支、Issue 或 PR/MR。
- 可能产生什么副作用。
- 如何回滚或取消。

不确定时，给 2-4 个短选项并等待用户选择。
