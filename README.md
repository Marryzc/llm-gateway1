# LLM Gateway

大模型统一接入与 Token 用量监控平台。

## 快速开始

```bash
# 复制环境变量
cp .env.example .env

# 启动服务（PostgreSQL + Redis + App）
docker compose up -d

# 或本地开发
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## 技术栈

- Python 3.11+ / FastAPI
- PostgreSQL 15 + Redis 7
- SQLAlchemy 2.0 + Alembic
- Jinja2 + HTMX + Alpine.js（管理后台）

## 主要功能

- **连接管理**：预置 Provider + 自定义 OpenAI 兼容连接
- **API 网关**：OpenAI 兼容 `/v1/chat/completions`，支持流式
- **Token 监控**：用量采集、实时 SSE 推送、历史明细
- **管理后台**：仪表盘、Playground、平台 API Key 管理

## API 文档

启动后访问：

- Swagger UI: http://localhost:8000/docs
- 静态文档页: http://localhost:8000/docs（Web 页面）

## 项目结构

详见 [docs/PRD.md](docs/PRD.md) 第 6.2 节。

## 数据库迁移

```bash
alembic upgrade head
```

## 测试

```bash
pytest
```
