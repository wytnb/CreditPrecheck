# System Map

## Runtime Components
- `api`: FastAPI 对外提供预审、审计、模拟查询接口。
- `simulators`: 从本地种子数据加载订单、物流、验收、应收账款、黑名单信息。
- `engine`: 聚合外部数据，执行确定性规则，补充 RAG 引用，生成预审结论。
- `audit`: 写入与读取 `trace_id` 对应的审计记录，支持重放。
- `cli`: 提供单次预审、种子数据初始化、回放、回归评估入口。

## Data Assets
- `datasets/seed/`: 主数据和示例申请。
- `datasets/regression/`: 回归用例与期望输出。
- `rag/knowledge/`: 知识文档与切分片段。
- `dify/agents/`: 多智能体 YAML 定义。

## API Surface
- `POST /api/v1/prechecks`
- `GET /api/v1/prechecks/{trace_id}`
- `GET /api/v1/audit/{trace_id}`
- `POST /api/v1/audit/{trace_id}/replay`
- `GET /api/v1/sim/orders/{order_id}`
- `GET /api/v1/sim/logistics/{shipment_id}`
- `GET /api/v1/sim/receivables/{receivable_id}`
- `GET /api/v1/sim/blacklist/{entity_id}`

## Decision Flow
1. 接收融资申请和合同检查信息。
2. 查询订单、物流/签收、验收、应收账款、黑名单数据。
3. 汇总风险规则命中和知识库引用。
4. 生成结构化结论与审计事件。
5. 存储 trace 并支持后续查询与 replay。

