# Initializer Audit

本文件用于检查当前初始化资产是否满足目标要求，并说明它参考了哪些高信号实践。

## 对目标要求的覆盖
| 目标 | 对应设计 |
| --- | --- |
| 让任何接手者快速上手 | `README.md` + `docs/INDEX.md` + `docs/project-overview.md` + `docs/system-map.md` |
| 让文档成为事实源 | `docs/INDEX.md` 中的单一事实源映射 + `AGENTS.md` 中的更新契约 |
| 让 Codex 执行时同步维护文档 | `AGENTS.md` 的文档影响判断、完成定义、输出期望 |
| 让 Codex 自主判断是否新增文档 | `AGENTS.md` 与 `docs/collaboration-workflow.md` 的新增文档规则 |
| 支持完整测试闭环 | `docs/testing-and-verification.md` + `AGENTS.md` 的测试与验证契约 |
| 支持频繁需求变更下稳定演进 | `docs/project-overview.md` 当前状态结构 + `docs/change-log.md` + `docs/decisions.md` |
| 结构轻量、按需扩展 | 核心骨架 + `docs/overlays/` + 专项文档按需新增 |
| 减少重复内容 | `docs/INDEX.md` 中每类信息只有一个权威文档 |
| 区分人类文档与 AI 文档 | `README.md` / `docs/*` 面向人类，`AGENTS.md` 面向 Codex |
| 可作为新项目通用初始化资产复用 | 根目录入口 + 占位符模板 + overlays + templates |
| Codex 自动总结问题并沉淀到 skill | `docs/lessons-inbox.md` + `docs/skill-promotion-policy.md` + `docs/skills/` |

## 对高信号实践的对齐
### 轻量常驻上下文
- 采用根目录 `AGENTS.md` 作为 AI 入口，避免把所有规则散落到多个文件中。
- 更深层信息按主题拆到 `docs/`，减少常驻上下文膨胀。

### Docs-as-code / handbook-first
- 文档与项目同目录维护。
- 任务完成定义中明确要求更新文档与验证记录。
- 聊天不作为事实源，文档才是持久层。

### 借鉴 ECC，但避免其缺点
- 借鉴点：模块化、执行闭环、经验沉淀、可扩展 overlay。
- 避免点：默认重型 harness、过多常驻规则、复杂 hooks、目录膨胀。

## 已知限制
- 当前仍是通用骨架，占位符尚未替换为真实项目信息。
- 首版没有实现 hooks 或自动脚本，因此执行稳定性依赖 `AGENTS.md` 契约是否被遵守。
- `docs/skills/` 当前是项目内权威版本，不会自动同步到外部 Codex skill 目录。

## 初始化完成判定
当以下条件满足时，这套资产可以作为某个真实项目的起点：
- `project-overview.md` 已填写真实目标、范围、当前状态
- `system-map.md` 已填写真实模块和边界
- 至少启用一个 overlay
- `testing-and-verification.md` 已补充真实命令、验证路径和发布检查
- `change-log.md` 已记录首次实例化
