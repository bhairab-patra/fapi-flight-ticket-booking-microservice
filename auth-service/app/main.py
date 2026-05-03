import logging
import socket
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from .config import settings
from .database import engine, Base
from .routers import auth_router, users_router
from .exceptions.handlers import http_exception_handler, validation_exception_handler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

S_NAME = settings.service_name
S_PORT = settings.service_port


async def _consul_register():
    sid = f"{S_NAME}-{S_PORT}"
    try:
        host_ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        host_ip = "127.0.0.1"
    payload = {
        "ID": sid, "Name": S_NAME, "Address": host_ip, "Port": S_PORT,
        "Tags": ["fastapi", "fbms", "auth"],
        "Check": {
            "HTTP": f"http://{host_ip}:{S_PORT}/health",
            "Interval": "10s", "Timeout": "5s",
            "DeregisterCriticalServiceAfter": "30s",
        },
        "Meta": {"version": "1.0.0"},
    }
    try:
        async with httpx.AsyncClient(timeout=5.0) as c:
            r = await c.put(
                f"http://{settings.consul_host}:{settings.consul_port}/v1/agent/service/register",
                json=payload,
            )
            r.raise_for_status()
        logger.info("Registered '%s' with Consul", S_NAME)
    except Exception as e:
        logger.warning("Consul registration failed (non-fatal): %s", e)


async def _consul_deregister():
    sid = f"{S_NAME}-{S_PORT}"
    try:
        async with httpx.AsyncClient(timeout=5.0) as c:
            await c.put(
                f"http://{settings.consul_host}:{settings.consul_port}/v1/agent/service/deregister/{sid}"
            )
        logger.info("Deregistered '%s' from Consul", S_NAME)
    except Exception as e:
        logger.warning("Consul deregistration failed: %s", e)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await _consul_register()
    yield
    await _consul_deregister()


app = FastAPI(
    title="Auth Service",
    description="User registration, JWT authentication, and profile management",
    version="1.0.0",
    lifespan=lifespan,
)

Instrumentator(excluded_handlers=["/metrics", "/health"]).instrument(app).expose(
    app, include_in_schema=False, tags=["Observability"]
)

app.add_middleware(
    CORSMiddleware, allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(auth_router)
app.include_router(users_router)


@app.get("/health", tags=["Observability"])
async def health():
    return {"status": "ok", "service": S_NAME}
