# Skill Promotion Policy

本文件定义 lessons 如何升级为可复用 skill。目标是保留长期有效的经验，避免把一次性噪音写成永久规则。

## 生命周期
1. 问题先进入 [`lessons-inbox.md`](./lessons-inbox.md)
2. 当同类问题重复出现或跨任务复现时，标记为 skill candidate
3. 满足晋升条件后，在 [`skills/`](./skills/README.md) 下新增或更新 skill
4. skill 过时或被替代时，更新状态，不直接删除历史

## 晋升条件
必须同时满足以下条件：
- 重复出现，或可合理预期会重复出现
- 触发条件明确，不是模糊建议
- 规避策略可执行，可以转化为检查清单或流程
- 对项目长期有效，不依赖某次临时上下文

## 不应晋升为 skill 的情况
- 一次性环境故障
- 没有稳定触发条件的个人偏好
- 只适用于当前会话的临时 workaround
- 还没被验证有效的“猜测性经验”

## Skill 内容要求
一个有效 skill 至少包含：
- 适用场景
- 触发信号
- 必做检查
- 推荐做法
- 常见误区
- 关联文档

## 存放位置
- 仓库内权威版本：`docs/skills/`
- 如后续需要同步到外部 Codex skill 目录，仍以仓库内版本为事实源

## 模板
使用 [`skills/_template.md`](./skills/_template.md) 创建新 skill。
