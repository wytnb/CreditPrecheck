# AGENTS.md

本仓库遵循 docs-first 协作方式，代码、文档、测试与知识资产必须一起演进。

## 开始前先读
- `docs/INDEX.md`
- `docs/project-overview.md`
- `docs/system-map.md`
- `docs/testing-and-verification.md`

## 单一事实源
- 项目目标、范围、核心术语：`docs/project-overview.md`
- 架构边界、接口和目录职责：`docs/system-map.md`
- 测试策略、回归范围、验证记录：`docs/testing-and-verification.md`
- 重要取舍：`docs/decisions.md`
- 最近变更：`docs/change-log.md`

## 执行要求
- 改代码时必须同步更新受影响文档。
- 新增公共字段名、状态名、原因码前，先更新领域文档与契约文档。
- 每次完成任务都要补对应验证；不能验证时要在 `docs/testing-and-verification.md` 记录缺口。
- 发现稳定可复用的流程再沉淀到 `docs/skills/`；一次性问题只记到 `docs/lessons-inbox.md`。

