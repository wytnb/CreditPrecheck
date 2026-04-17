# Collaboration Workflow

## 工作原则
- 先更新事实源，再围绕事实推进实现。
- 文档是项目上下文的持久层，聊天只是临时层。
- 任务完成必须包含文档更新、验证结果和剩余风险。

## 需求变更进入方式
### 小变更
适用于不改变项目目标和系统边界的小功能、缺陷修复、参数调整。

处理方式：
- 更新 `change-log.md`
- 如行为或测试面变化，更新对应事实源文档

### 中等变更
适用于改变行为、接口、依赖、测试策略，但不改变长期方向的变化。

处理方式：
- 更新 `project-overview.md` 的当前状态或范围
- 更新 `system-map.md` / `testing-and-verification.md`
- 在 `change-log.md` 记录变化

### 大变更
适用于改变产品方向、架构边界、关键流程或长期协作方式的变化。

处理方式：
- 先更新 `project-overview.md`
- 新增或更新 `decisions.md`
- 需要时新增专项文档并在 `INDEX.md` 注册
- 再进入实现

## 任务完成定义
一个任务完成时，至少要满足：
- 实现或配置变更已完成
- 受影响文档已更新
- 已执行相关测试或明确记录缺口
- 已记录已知风险与后续动作
- 若出现复发性问题，已写入 `lessons-inbox.md`

## 文档更新责任矩阵
| 变化类型 | 必更文档 |
| --- | --- |
| 项目目标或范围变化 | `project-overview.md`, `change-log.md` |
| 架构/边界变化 | `system-map.md`, `decisions.md`, `change-log.md` |
| 行为/接口变化 | 对应事实源文档, `change-log.md` |
| 测试策略变化 | `testing-and-verification.md`, `change-log.md` |
| 流程/协作约定变化 | `collaboration-workflow.md`, `decisions.md` |
| 执行坑点/验证缺口 | `lessons-inbox.md` |
| 可复用长期经验 | `skill-promotion-policy.md` 和 `skills/` 下相应 skill |

## 何时需要新增专项文档
- 某个子系统或流程被三个以上地方重复引用
- 某个主题已经需要独立维护验证、运行或故障处理方式
- 某类变更反复需要补充同一类解释

新增专项文档后：
- 在 `INDEX.md` 添加入口
- 在原事实源文档添加最短指向
- 不复制原有事实
