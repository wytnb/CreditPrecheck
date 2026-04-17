# Project Type Overlays

overlay 用于补充项目类型差异，不替代核心骨架。

## 使用原则
- 核心事实仍然写在通用文档中。
- overlay 只补充“这个项目类型独有的边界、测试面、运行风险和常见专项文档”。
- 一个项目可以启用多个 overlay，例如 `web-frontend` + `api-backend`。

## 可用 overlay
- [`web-frontend.md`](./web-frontend.md)
- [`api-backend.md`](./api-backend.md)
- [`cli-automation.md`](./cli-automation.md)
- [`sdk-library.md`](./sdk-library.md)
- [`data-ai-agent.md`](./data-ai-agent.md)
- [`mobile-desktop.md`](./mobile-desktop.md)

## 启用方式
1. 选择最贴近项目形态的 overlay。
2. 将 overlay 中的检查项合并到 `project-overview.md`、`system-map.md`、`testing-and-verification.md`。
3. 不要把 overlay 内容原样复制到多个文档；只在事实源文档中落地最终结论。
