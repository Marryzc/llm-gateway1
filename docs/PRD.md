# LLM Gateway Platform — 产品需求文档（PRD）

| 属性 | 内容 |
|------|------|
| 文档版本 | v1.0 |
| 创建日期 | 2026-06-07 |
| 技术栈 | Python 3.11+ / FastAPI |
| 目标周期 | 4 周 MVP |
| 文档状态 | 待评审 |

---

## 1. 产品概述

### 1.1 产品名称（暂定）

**LLM Gateway** — 大模型统一接入与 Token 用量监控平台

### 1.2 产品定位

面向开发者和中小团队的大模型 API 网关：在一个平台内配置、管理多家大模型 Provider 连接，通过统一 OpenAI 兼容接口对外提供服务，并**实时展示各连接的 Token 消耗情况**。

### 1.3 背景与机会

- 市面大模型 Provider 众多（OpenAI、Anthropic、DeepSeek、通义、智谱等），API 格式、鉴权、计费方式各异
- 开发者需要在多个平台分别申请 Key、分别对接，切换模型成本高
- Token 消耗分散在各平台控制台，难以统一监控和控成本
- 自建 vLLM / Ollama 等本地服务也需要统一的代理入口

### 1.4 产品愿景

> 一处配置，接遍所有大模型；每一次调用，Token 消耗实时可见。

### 1.5 产品形态

| 组件 | 说明 |
|------|------|
| **API 网关** | 对外提供 OpenAI 兼容的 `/v1/chat/completions` 接口 |
| **管理后台** | Web 控制台：连接管理、Playground、用量仪表盘 |
| **用量采集** | 每次请求自动记录 Token，支持实时推送 |

---

## 2. 目标与成功指标

### 2.1 业务目标

| 目标 | 说明 |
|------|------|
| 降低接入成本 | 业务方只需对接一套 API，后台切换 Provider 无需改代码 |
| 透明化用量 | 用户能实时看到每个连接、每个模型的 Token 消耗 |
| 支持自定义 | 任意 OpenAI 兼容服务可通过 Base URL 接入 |

### 2.2 MVP 成功指标（上线后 30 天）

| 指标 | 目标值 |
|------|--------|
| 注册用户 | ≥ 30 |
| 活跃连接数（至少 1 次调用） | ≥ 50 |
| 日 API 调用量 | ≥ 500 次 |
| Playground 使用率 | ≥ 40% 注册用户使用过 |
| 核心流程完成率 | 注册 → 添加连接 → 成功调用 ≥ 60% |

### 2.3 非目标（MVP 不做）

- 复杂计费、分账、发票系统
- 模型微调、Embedding、图像生成等全 API 覆盖
- 高可用多节点集群部署
- 团队协作与细粒度 RBAC
- 自动模型发现（MVP 阶段手动配置模型列表）

---

## 3. 用户画像

### 3.1 独立开发者 — 小李

- **场景**：个人 AI 应用，需要在 GPT-4o 和 DeepSeek 之间切换以控制成本
- **痛点**：两个平台分别管理 Key，不知道哪个更省钱
- **期望**：一个 Key 调所有模型，仪表盘看用量

### 3.2 小团队技术负责人 — 王工

- **场景**：团队 3–5 人，多个项目共用大模型资源
- **痛点**：各项目 Token 消耗不透明，无法按项目归因
- **期望**：统一网关 + 按连接/模型统计（V2 按 API Key 归因）

### 3.3 进阶用户 — 自建服务

- **场景**：本地部署 Ollama / vLLM，同时接入云端 API 做 fallback
- **痛点**：本地服务没有统一的监控面板
- **期望**：自定义 Base URL 接入，和云端模型一样监控 Token

---

## 4. 功能需求

### 4.1 功能总览

```
┌─────────────────────────────────────────────────────────┐
│                    LLM Gateway Platform                  │
├─────────────┬─────────────┬──────────────┬──────────────┤
│  连接管理    │  API 网关    │  Token 监控   │  管理后台     │
│  (F-001)    │  (F-010)    │  (F-020)     │  (F-030)     │
├─────────────┼─────────────┼──────────────┼──────────────┤
│ 预置Provider│ 统一代理     │ 实时统计      │ 用户认证      │
│ 自定义连接   │ 流式响应     │ 历史明细      │ Playground   │
│ 连接测试     │ 错误处理     │ SSE 推送      │ API Key 管理  │
└─────────────┴─────────────┴──────────────┴──────────────┘
```

---

### 4.2 F-001 大模型连接管理

#### F-001-01 预置 Provider 对接

**描述**：系统内置主流大模型 Provider 模板，用户填写 API Key 即可创建连接。

**MVP 支持列表**：

| Provider ID | 名称 | 协议 | 默认 Base URL | 优先级 |
|-------------|------|------|---------------|--------|
| `openai` | OpenAI | OpenAI-compatible | `https://api.openai.com/v1` | P0 |
| `anthropic` | Anthropic (Claude) | Anthropic Messages API | `https://api.anthropic.com` | P0 |
| `deepseek` | DeepSeek | OpenAI-compatible | `https://api.deepseek.com/v1` | P0 |
| `dashscope` | 阿里云百炼 | OpenAI-compatible | `https://dashscope.aliyuncs.com/compatible-mode/v1` | P1 |
| `zhipu` | 智谱 AI | OpenAI-compatible | `https://open.bigmodel.cn/api/paas/v4` | P1 |

**验收标准**：
- [ ] 用户选择 Provider 类型后，Base URL 自动填充默认值
- [ ] 填写 API Key 和至少 1 个模型 ID 后可保存
- [ ] 保存前可点击「测试连接」验证 Key 有效性
- [ ] 测试成功返回模型响应预览；失败返回明确错误信息

#### F-001-02 自定义连接

**描述**：支持接入任意 OpenAI Chat Completions 兼容服务。

**字段要求**：

| 字段 | 必填 | 说明 |
|------|------|------|
| 连接名称 | 是 | 用户自定义，如「本地 Ollama」 |
| Provider 类型 | 是 | 固定为 `custom` |
| Base URL | 是 | 如 `http://localhost:11434/v1` |
| API Key | 否 | 部分本地服务无需 Key |
| 模型列表 | 是 | 手动添加，如 `llama3`、`qwen2.5` |
| 额外 Headers | 否 | JSON 格式，如 `{"X-Custom": "value"}` |
| 超时（秒） | 否 | 默认 60，范围 5–300 |
| 备注 | 否 | 文本 |

**验收标准**：
- [ ] 自定义连接可正常创建、编辑、删除
- [ ] 支持无 API Key 的连接（Key 字段留空）
- [ ] 额外 Headers 正确附加到 upstream 请求
- [ ] 连接可启用/禁用，禁用后网关拒绝路由到该连接

#### F-001-03 连接 CRUD

**描述**：用户对连接进行增删改查。

**业务规则**：
- 每个用户最多创建 **10 个连接**（MVP 限制，可配置）
- 删除连接时，关联的 UsageLog **保留**（软关联，connection_id 标记为已删除）
- API Key 存储前使用 AES-256-GCM 加密，界面仅显示 `sk-****末4位`
- 编辑时可选择「保留原 Key」或「更新 Key」

**验收标准**：
- [ ] 连接列表展示：名称、Provider、状态、今日 Token、最近使用时间
- [ ] 支持按 Provider 类型、启用状态筛选
- [ ] 删除需二次确认

---

### 4.3 F-010 API 网关（统一代理）

#### F-010-01 OpenAI 兼容接口

**描述**：对外暴露标准 Chat Completions API，业务方无需感知底层 Provider。

**Endpoint**：

```
POST /v1/chat/completions
Authorization: Bearer <platform_api_key>
Content-Type: application/json
```

**请求体**（标准 OpenAI 格式）：

```json
{
  "model": "gpt-4o",
  "messages": [
    {"role": "user", "content": "Hello"}
  ],
  "stream": false,
  "temperature": 0.7
}
```

**路由规则**：

| 优先级 | 规则 | 示例 |
|--------|------|------|
| 1 | Header 指定连接 | `X-Connection-Id: conn_abc123` |
| 2 | model 前缀 | `conn_abc123/gpt-4o` |
| 3 | 用户默认连接 | 用户在后台设置的 default_connection_id |
| 4 | 按模型名匹配 | 在启用连接中查找包含该 model 的连接 |

**响应**：保持 upstream 原始格式，必须包含 `usage` 字段（若 upstream 无则网关补充估算值）。

**验收标准**：
- [ ] 非流式请求正常返回完整响应
- [ ] 流式请求（`stream: true`）返回 SSE 格式
- [ ] 无效 API Key 返回 401
- [ ] 找不到可用连接返回 404，附带可读错误
- [ ] upstream 超时返回 504，附带连接名称

#### F-010-02 流式响应支持

**描述**：完整支持 `stream: true` 的 SSE 流式输出。

**业务规则**：
- 逐 chunk 转发给客户端，不缓冲完整响应
- 在 stream 结束时（或收到 `usage` chunk）记录 Token
- 若 upstream 不在 stream 中返回 usage，stream 结束后用 tokenizer 估算

**验收标准**：
- [ ] 流式响应首字节延迟（TTFB）与直连 upstream 差异 < 200ms
- [ ] stream 中断时记录 partial usage（若有）或标记为 error
- [ ] 客户端断开连接时，upstream 请求正确 cancel

#### F-010-03 Provider 适配层

**描述**：Python 抽象层统一不同 Provider 的请求/响应格式。

**接口定义**：

```python
class BaseProvider(Protocol):
    async def chat(self, request: ChatRequest) -> ChatResponse: ...
    async def chat_stream(self, request: ChatRequest) -> AsyncIterator[StreamChunk]: ...
    def parse_usage(self, response: dict) -> TokenUsage | None: ...
```

**适配器列表（MVP）**：

| 适配器 | 覆盖 Provider |
|--------|---------------|
| `OpenAICompatibleProvider` | openai, deepseek, dashscope, zhipu, custom |
| `AnthropicProvider` | anthropic |

**验收标准**：
- [ ] 新增 OpenAI 兼容 Provider 无需写新适配器，仅加配置
- [ ] Anthropic 请求自动转换为 Messages API 格式
- [ ] 各适配器有单元测试，mock upstream 响应

---

### 4.4 F-020 Token 用量监控

#### F-020-01 用量采集

**描述**：每次 API 调用（含 Playground）自动记录 Token 消耗。

**记录字段**：

| 字段 | 类型 | 说明 |
|------|------|------|
| `id` | UUID | 主键 |
| `user_id` | UUID | 所属用户 |
| `connection_id` | UUID | 使用的连接 |
| `model` | string | 模型 ID |
| `prompt_tokens` | int | 输入 Token |
| `completion_tokens` | int | 输出 Token |
| `total_tokens` | int | 合计 |
| `is_estimated` | bool | 是否为估算值 |
| `latency_ms` | int | 请求耗时 |
| `status` | enum | success / error / timeout |
| `source` | enum | api / playground |
| `request_id` | string | 唯一请求 ID |
| `created_at` | datetime | 记录时间 |

**采集时机**：
- 非流式：收到完整响应后立即写入
- 流式：stream 结束或收到 usage chunk 后写入
- 异步写入：不阻塞响应返回（使用 BackgroundTasks 或 asyncio.create_task）

**验收标准**：
- [ ] 100% 的成功请求有 usage 记录
- [ ] 估算值在 UI 和 API 响应中明确标记 `is_estimated: true`
- [ ] 写入延迟不影响 API 响应时间（P99 增加 < 10ms）

#### F-020-02 实时 Token 展示

**描述**：管理后台实时展示 Token 消耗，无需手动刷新页面。

**展示维度**：

| 维度 | 指标 |
|------|------|
| 全局 | 今日总 Token、今日请求数、今日错误率 |
| 按连接 | 各连接今日 Token 及占比 |
| 按模型 | Top 5 模型今日 Token |
| 趋势 | 近 24 小时每小时 Token 折线图 |

**实时机制**：
- 后端：每次 usage 写入后，更新 Redis 计数器并发布事件
- 前端：通过 SSE 订阅 `/api/v1/usage/stream`
- 推送频率：有新记录时立即推送；无新记录时 30 秒心跳

**SSE 事件格式**：

```json
event: usage_update
data: {
  "today_total_tokens": 1284520,
  "today_request_count": 342,
  "by_connection": [
    {"connection_id": "...", "name": "OpenAI 生产", "tokens": 892100, "percentage": 69.4}
  ],
  "latest_log": {
    "model": "gpt-4o",
    "total_tokens": 205,
    "created_at": "2026-06-07T10:30:00Z"
  }
}
```

**验收标准**：
- [ ] 仪表盘数字在 usage 写入后 3 秒内自动更新
- [ ] Playground 对话完成后，侧边栏 Token 计数立即刷新
- [ ] SSE 断线后自动重连，重连后推送全量快照

#### F-020-03 用量明细

**描述**：分页查询历史请求记录。

**筛选条件**：
- 时间范围（今日 / 7 天 / 30 天 / 自定义）
- 连接
- 模型
- 状态（success / error）
- 来源（api / playground）

**列表字段**：时间、连接名、模型、prompt/completion/total tokens、耗时、状态、request_id

**验收标准**：
- [ ] 默认按时间倒序，每页 20 条
- [ ] 支持导出 CSV（V1.1，MVP 可不做）
- [ ] 日志保留 90 天（MVP 可配置为 30 天）

---

### 4.5 F-030 管理后台

#### F-030-01 用户认证

**描述**：用户注册、登录、会话管理。

**MVP 方案**：
- 邮箱 + 密码注册登录
- JWT Access Token（15 分钟）+ Refresh Token（7 天）
- 密码 bcrypt 哈希存储

**验收标准**：
- [ ] 注册需邮箱格式校验 + 密码 ≥ 8 位
- [ ] 登录失败 5 次锁定 15 分钟
- [ ] Token 过期后可用 Refresh Token 续期

#### F-030-02 Playground

**描述**：后台内置对话测试工具，验证连接配置并查看 Token。

**功能**：
- 选择连接 + 模型
- 多轮对话（messages 历史）
- 支持流式 / 非流式切换
- 右侧面板实时显示：本次 prompt/completion/total tokens
- 底部展示累计本次会话 Token

**验收标准**：
- [ ] 选择禁用连接时提示并阻止发送
- [ ] 流式模式下逐字显示，结束后显示 Token 统计
- [ ] Playground 请求计入 usage 日志（source=playground）

#### F-030-03 平台 API Key 管理

**描述**：用户生成平台级 API Key，供业务应用调用网关。

**规则**：
- 每个用户最多 5 个平台 Key（MVP）
- Key 格式：`lgw_sk_<random_32>`（lgw = LLM Gateway）
- 创建时完整显示一次，之后仅显示前缀 + 末 4 位
- 支持命名、启用/禁用、删除

**验收标准**：
- [ ] 使用有效平台 Key 可调用 `/v1/chat/completions`
- [ ] 禁用 Key 返回 401
- [ ] Key 仅存储 hash（SHA-256），不存明文

---

## 5. 页面与交互

### 5.1 信息架构

```
/login, /register
/dashboard          ← 默认首页，Token 仪表盘
/connections        ← 连接列表
/connections/new    ← 新建连接
/connections/:id    ← 编辑连接
/playground         ← 对话测试
/usage              ← 用量明细
/settings/keys      ← 平台 API Key
/settings/profile   ← 个人设置
/docs               ← API 文档（静态）
```

### 5.2 页面说明

#### 仪表盘 `/dashboard`

| 区域 | 内容 |
|------|------|
| 顶部卡片 | 今日总 Token、请求数、错误率（实时） |
| 左栏 | 近 24h Token 折线图 |
| 右栏 | 按连接占比饼图 |
| 底部 | 最近 10 条请求实时滚动列表 |

#### 连接管理 `/connections`

| 区域 | 内容 |
|------|------|
| 顶部 | 「新建连接」按钮 + 筛选器 |
| 表格 | 名称、Provider、模型数、状态、今日 Token、操作 |
| 操作 | 编辑、测试、启用/禁用、删除 |

#### Playground `/playground`

| 区域 | 内容 |
|------|------|
| 左栏 70% | 连接/模型选择 + 对话区 + 输入框 |
| 右栏 30% | 本次 Token 统计 + 会话累计 + 连接信息 |

---

## 6. 技术方案（Python）

### 6.1 技术栈

| 层级 | 选型 | 版本 |
|------|------|------|
| 语言 | Python | 3.11+ |
| Web 框架 | FastAPI | 0.110+ |
| ORM | SQLAlchemy | 2.0+ |
| 迁移 | Alembic | 1.13+ |
| 数据库 | PostgreSQL | 15+ |
| 缓存 | Redis | 7+ |
| HTTP 客户端 | httpx | 0.27+（async） |
| 认证 | python-jose + passlib | JWT + bcrypt |
| 加密 | cryptography | AES-256-GCM |
| Token 估算 | tiktoken | OpenAI 系模型 |
| 任务队列 | — | MVP 用 BackgroundTasks，无需 Celery |
| 管理后台 UI | Jinja2 + HTMX + Alpine.js | 轻量 SSR，快速 MVP |
| 图表 | Chart.js | 仪表盘 |
| 部署 | Docker + docker-compose | 本地 & 生产 |
| 反向代理 | Nginx / Caddy | 生产环境 |

### 6.2 项目结构

```
llm-gateway/
├── app/
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置（pydantic-settings）
│   ├── dependencies.py         # 依赖注入
│   │
│   ├── api/
│   │   ├── v1/
│   │   │   ├── router.py
│   │   │   ├── auth.py         # 注册/登录
│   │   │   ├── connections.py  # 连接 CRUD
│   │   │   ├── gateway.py      # /v1/chat/completions 代理
│   │   │   ├── usage.py        # 统计 & SSE
│   │   │   ├── keys.py         # 平台 API Key
│   │   │   └── playground.py   # Playground API
│   │   └── deps.py
│   │
│   ├── models/                 # SQLAlchemy models
│   │   ├── user.py
│   │   ├── connection.py
│   │   ├── usage_log.py
│   │   └── platform_key.py
│   │
│   ├── schemas/                # Pydantic schemas
│   │   ├── connection.py
│   │   ├── chat.py
│   │   └── usage.py
│   │
│   ├── services/
│   │   ├── connection_service.py
│   │   ├── gateway_service.py
│   │   ├── usage_service.py
│   │   ├── crypto_service.py   # Key 加解密
│   │   └── token_estimator.py  # Token 估算
│   │
│   ├── providers/              # LLM Provider 适配器
│   │   ├── base.py
│   │   ├── openai_compatible.py
│   │   └── anthropic.py
│   │
│   ├── templates/              # Jinja2 模板
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── connections/
│   │   └── playground.html
│   │
│   └── static/                 # CSS / JS
│
├── alembic/                    # 数据库迁移
├── tests/
│   ├── test_providers/
│   ├── test_gateway/
│   └── test_usage/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml              # 依赖管理（Poetry 或 uv）
├── .env.example
└── docs/
    └── PRD.md
```

### 6.3 核心数据模型

```python
# app/models/connection.py
class Connection(Base):
    __tablename__ = "connections"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    name: Mapped[str] = mapped_column(String(100))
    provider: Mapped[str] = mapped_column(String(50))  # openai|anthropic|custom|...
    base_url: Mapped[str | None] = mapped_column(String(500))
    api_key_enc: Mapped[str | None] = mapped_column(Text)  # AES 加密
    models: Mapped[list] = mapped_column(JSON, default=list)
    extra_headers: Mapped[dict | None] = mapped_column(JSON)
    timeout: Mapped[int] = mapped_column(Integer, default=60)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, onupdate=func.now())


# app/models/usage_log.py
class UsageLog(Base):
    __tablename__ = "usage_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    connection_id: Mapped[str] = mapped_column(ForeignKey("connections.id"), index=True)
    model: Mapped[str] = mapped_column(String(100))
    prompt_tokens: Mapped[int] = mapped_column(Integer, default=0)
    completion_tokens: Mapped[int] = mapped_column(Integer, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, default=0)
    is_estimated: Mapped[bool] = mapped_column(Boolean, default=False)
    latency_ms: Mapped[int | None] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20))  # success|error|timeout
    source: Mapped[str] = mapped_column(String(20))    # api|playground
    request_id: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    error_message: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)
```

### 6.4 Redis 数据结构

| Key 模式 | 类型 | 用途 | TTL |
|----------|------|------|-----|
| `usage:daily:{user_id}:{date}` | Hash | 按 connection_id 累计 Token | 48h |
| `usage:total:{user_id}:{date}` | String | 今日总 Token | 48h |
| `usage:events:{user_id}` | Pub/Sub | SSE 推送触发 | — |

### 6.5 环境变量

```env
# .env.example
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/llm_gateway
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-jwt-secret
ENCRYPTION_KEY=your-32-byte-aes-key-base64
APP_ENV=development
CORS_ORIGINS=http://localhost:8000
LOG_LEVEL=INFO
```

---

## 7. API 接口清单

### 7.1 认证

| Method | Path | 说明 |
|--------|------|------|
| POST | `/api/v1/auth/register` | 注册 |
| POST | `/api/v1/auth/login` | 登录，返回 JWT |
| POST | `/api/v1/auth/refresh` | 刷新 Token |
| GET | `/api/v1/auth/me` | 当前用户信息 |

### 7.2 连接管理

| Method | Path | 说明 |
|--------|------|------|
| GET | `/api/v1/connections` | 列表（含今日 Token 摘要） |
| POST | `/api/v1/connections` | 创建 |
| GET | `/api/v1/connections/{id}` | 详情 |
| PUT | `/api/v1/connections/{id}` | 更新 |
| DELETE | `/api/v1/connections/{id}` | 删除 |
| POST | `/api/v1/connections/{id}/test` | 测试连接 |
| PATCH | `/api/v1/connections/{id}/toggle` | 启用/禁用 |

### 7.3 网关（OpenAI 兼容）

| Method | Path | 说明 |
|--------|------|------|
| POST | `/v1/chat/completions` | 统一 Chat API（平台 Key 鉴权） |
| GET | `/v1/models` | 列出用户所有可用模型 |

### 7.4 用量

| Method | Path | 说明 |
|--------|------|------|
| GET | `/api/v1/usage/summary` | 汇总统计 |
| GET | `/api/v1/usage/logs` | 明细分页 |
| GET | `/api/v1/usage/stream` | SSE 实时推送 |
| GET | `/api/v1/usage/chart/hourly` | 近 24h  hourly 数据 |

### 7.5 平台 Key

| Method | Path | 说明 |
|--------|------|------|
| GET | `/api/v1/keys` | 列表 |
| POST | `/api/v1/keys` | 创建（返回完整 Key 一次） |
| DELETE | `/api/v1/keys/{id}` | 删除 |
| PATCH | `/api/v1/keys/{id}/toggle` | 启用/禁用 |

### 7.6 Playground

| Method | Path | 说明 |
|--------|------|------|
| POST | `/api/v1/playground/chat` | 对话（JWT 鉴权，支持 stream） |

---

## 8. 非功能需求

### 8.1 性能

| 指标 | 要求 |
|------|------|
| 网关代理延迟 overhead | P99 < 50ms（不含 upstream） |
| 仪表盘首屏加载 | < 2s |
| SSE 推送延迟 | usage 写入后 < 3s 到达前端 |
| 并发 | MVP 支持 50 并发请求 |

### 8.2 安全

| 要求 | 实现 |
|------|------|
| API Key 存储 | AES-256-GCM 加密，Master Key 来自环境变量 |
| 平台 Key 存储 | SHA-256 hash，不可逆 |
| 传输 | 生产环境强制 HTTPS |
| 日志脱敏 | 请求/响应 body 不写入日志，仅记录 metadata |
| 限流 | 每平台 Key 默认 60 req/min（可配置） |

### 8.3 可靠性

| 要求 | 实现 |
|------|------|
| upstream 超时 | 可配置，默认 60s，返回 504 |
| upstream 错误 | 透传 status code，记录 error usage |
| 数据库写入失败 | 重试 1 次，失败记 error log 但不影响 API 响应 |
| SSE 断线 | 客户端指数退避重连 |

### 8.4 可观测性

- 结构化 JSON 日志（structlog）
- 每个请求带 `request_id`（X-Request-ID header）
- 健康检查：`GET /health`（检查 DB + Redis 连通性）

---

## 9. MVP 迭代计划

### 第 1 周：基础架构 + OpenAI 系

| 天 | 任务 | 交付 |
|----|------|------|
| 1 | 项目初始化、Docker Compose、DB 模型、Alembic | 可运行的空项目 |
| 2 | 用户认证（注册/登录/JWT） | 认证 API + 登录页 |
| 3 | Connection CRUD + Key 加密 | 连接管理 API + 页面 |
| 4 | OpenAICompatibleProvider + 网关代理 | 可转发 OpenAI/DeepSeek |
| 5 | Usage 采集 + 落库 | 每次请求有 Token 记录 |
| 6–7 | 连接测试 + 自定义连接 | 完整连接管理 |

### 第 2 周：多 Provider + 统计

| 天 | 任务 | 交付 |
|----|------|------|
| 8 | AnthropicProvider 适配 | Claude 可用 |
| 9 | 用量汇总 API + Redis 计数 | 统计接口 |
| 10 | 仪表盘页面 + Chart.js | 静态图表 |
| 11 | 用量明细页 | 分页列表 + 筛选 |
| 12–14 | Playground（含流式） | 可试聊 + 看 Token |

### 第 3 周：实时 + 平台化

| 天 | 任务 | 交付 |
|----|------|------|
| 15 | SSE 实时推送 | 仪表盘自动刷新 |
| 16 | 平台 API Key 管理 | 对外网关鉴权 |
| 17 | 流式网关完善 + usage in stream | 完整 streaming |
| 18 | Token 估算（tiktoken） | 无 usage 时估算 |
| 19–21 | 错误处理、限流、日志 | 生产级基础 |

### 第 4 周：打磨 + 上线

| 天 | 任务 | 交付 |
|----|------|------|
| 22–23 | UI polish、响应式适配 | 可用界面 |
| 24 | API 文档页 | 静态 docs |
| 25 | 安全审计、.env 检查 | 安全检查清单 |
| 26–28 | 测试、修 bug、性能调优 | 稳定版本 |
| 29–30 | 部署、Landing Page、发布 | 上线 MVP |

---

## 10. 验收清单（MVP 发布标准）

### 10.1 功能验收

- [ ] 用户可注册、登录、管理会话
- [ ] 可创建 OpenAI、Anthropic、DeepSeek、自定义连接
- [ ] 连接可测试、启用、禁用、删除
- [ ] 平台 API Key 可创建，用于调用 `/v1/chat/completions`
- [ ] 网关支持非流式和流式 Chat Completions
- [ ] 每次成功/失败请求均有 UsageLog 记录
- [ ] 仪表盘展示今日 Token、按连接分布、24h 趋势
- [ ] SSE 实时推送，3 秒内更新
- [ ] Playground 可对话并实时显示 Token
- [ ] 用量明细可分页、筛选

### 10.2 非功能验收

- [ ] Docker Compose 一键启动（app + postgres + redis）
- [ ] 所有 API Key 加密存储，日志无敏感信息
- [ ] 网关 P99 overhead < 50ms
- [ ] 核心路径单元测试覆盖率 ≥ 70%
- [ ] `/health` 返回 DB + Redis 状态

---

## 11. 风险与依赖

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| Anthropic API 格式差异大 | 适配延迟 | 第 2 周初启动，预留 2 天 |
| 流式响应无 usage | 统计不准 | tiktoken 估算 + 明确标记 |
| 国内 Provider 网络问题 | 连接测试失败 | 超时配置 + 重试 + 友好提示 |
| SSE 在 Nginx 后缓冲 | 实时性下降 | 配置 `X-Accel-Buffering: no` |
| 用户 API Key 泄露 | 安全风险 | 加密存储 + 界面脱敏 + 限流 |

**外部依赖**：
- 各 LLM Provider 的 API 可用性（不受控）
- PostgreSQL、Redis 服务
- 用户自行提供各 Provider 的 API Key

---

## 12. 附录

### 12.1 名词解释

| 术语 | 定义 |
|------|------|
| Connection | 用户配置的一个大模型 Provider 连接 |
| Provider | 大模型服务提供商（OpenAI、Anthropic 等） |
| Platform API Key | 用户调用本平台网关的鉴权 Key |
| Upstream | 上游大模型 API 服务 |
| UsageLog | 单次 API 调用的 Token 消耗记录 |

### 12.2 参考竞品

| 产品 | 特点 | 我们的差异 |
|------|------|-----------|
| OpenRouter | 聚合多模型，按 Token 计费 | 我们侧重「自带 Key + 统一监控」 |
| One API | 开源，Go 实现 | Python 生态，更轻量，实时 SSE 仪表盘 |
| LiteLLM | Python SDK/Proxy | 我们有完整 Web 管理后台 |
| Helicone | 可观测性 | 我们是网关 + 监控一体 |

### 12.3 后续版本规划（V1.1+）

| 版本 | 功能 |
|------|------|
| V1.1 | 按平台 Key 归因统计、CSV 导出、配额告警 |
| V1.2 | 通义/智谱 Provider、Embedding API |
| V1.3 | 团队协作、多用户 RBAC |
| V2.0 | 按 Token 代售、计费系统 |

---

*文档结束 — 如有疑问请联系产品负责人评审。*
