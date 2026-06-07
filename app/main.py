import uuid
from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text

from app.api.v1.router import api_router, gateway_router
from app.config import settings
from app.database import close_redis, engine, get_redis

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()

templates = Jinja2Templates(directory="app/templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_redis()
    await engine.dispose()


app = FastAPI(
    title="LLM Gateway",
    description="Unified LLM API gateway with token usage monitoring",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/swagger",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
app.include_router(api_router)
app.include_router(gateway_router)


@app.middleware("http")
async def request_id_middleware(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
async def health_check():
    db_status = "ok"
    redis_status = "ok"

    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"error: {e}"

    try:
        redis = await get_redis()
        await redis.ping()
    except Exception as e:
        redis_status = f"error: {e}"

    status_code = 200 if db_status == "ok" and redis_status == "ok" else 503
    return JSONResponse(
        status_code=status_code,
        content={"status": "healthy" if status_code == 200 else "unhealthy", "db": db_status, "redis": redis_status},
    )


# --- Web UI routes (SSR) ---


@app.get("/")
async def root():
    return {"message": "LLM Gateway API", "docs": "/docs"}


@app.get("/dashboard")
async def dashboard_page(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/connections")
async def connections_page(request: Request):
    return templates.TemplateResponse("connections/list.html", {"request": request})


@app.get("/connections/new")
async def connections_new_page(request: Request):
    return templates.TemplateResponse("connections/form.html", {"request": request, "connection": None})


@app.get("/connections/{connection_id}")
async def connections_edit_page(request: Request, connection_id: str):
    return templates.TemplateResponse(
        "connections/form.html", {"request": request, "connection_id": connection_id}
    )


@app.get("/playground")
async def playground_page(request: Request):
    return templates.TemplateResponse("playground.html", {"request": request})


@app.get("/usage")
async def usage_page(request: Request):
    return templates.TemplateResponse("usage.html", {"request": request})


@app.get("/settings/keys")
async def keys_page(request: Request):
    return templates.TemplateResponse("settings/keys.html", {"request": request})


@app.get("/login")
async def login_page(request: Request):
    return templates.TemplateResponse("auth/login.html", {"request": request})


@app.get("/register")
async def register_page(request: Request):
    return templates.TemplateResponse("auth/register.html", {"request": request})


@app.get("/docs")
async def docs_page(request: Request):
    return templates.TemplateResponse("docs.html", {"request": request})
