import logging
import socket
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator

from .config import settings
from .routers import router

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
        "Tags": ["fastapi", "fbms", "search"],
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
    except Exception as e:
        logger.warning("Consul deregistration failed: %s", e)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await _consul_register()
    yield
    await _consul_deregister()


app = FastAPI(
    title="Search Service",
    description="Stateless flight search — queries flight-service, applies pricing, filtering and sorting",
    version="1.0.0",
    lifespan=lifespan,
)

Instrumentator(excluded_handlers=["/metrics", "/health"]).instrument(app).expose(
    app, include_in_schema=False, tags=["Observability"]
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(router)


@app.get("/health", tags=["Observability"])
async def health():
    return {"status": "ok", "service": S_NAME}
