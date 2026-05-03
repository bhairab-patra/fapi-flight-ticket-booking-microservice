import logging
import socket
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from prometheus_fastapi_instrumentator import Instrumentator

from .config import settings
from .auth import verify_token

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
        "Tags": ["fastapi", "fbms", "gateway"],
        "Check": {
            "HTTP": f"http://{host_ip}:{S_PORT}/health",
            "Interval": "10s", "Timeout": "5s",
            "DeregisterCriticalServiceAfter": "30s",
        },
        "Meta": {"version": "1.0.0", "framework": "fastapi"},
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
    await _consul_register()
    yield
    await _consul_deregister()


app = FastAPI(
    title="Flight Booking Management — API Gateway",
    description=(
        "Single entry point: JWT validation, reverse proxy, service discovery via Consul. "
        "Metrics at /metrics, service catalog at http://localhost:8500/ui"
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ── Prometheus metrics exposed at /metrics ────────────────────────────────────
Instrumentator(
    should_group_status_codes=False,
    should_ignore_untemplated=True,
    should_instrument_requests_inprogress=True,
    excluded_handlers=["/metrics", "/health"],
).instrument(app).expose(app, include_in_schema=False, tags=["Observability"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

security = HTTPBearer(auto_error=False)

OPEN_PATHS = {
    "/api/auth/register", "/api/auth/login", "/api/auth/refresh",
    "/api/flights/search", "/api/search",
    "/api/airports", "/api/airlines",
    "/docs", "/openapi.json", "/health", "/metrics",
}

SERVICE_ROUTES = {
    "/api/auth":          settings.auth_service_url,
    "/api/users":         settings.auth_service_url,
    "/api/flights":       settings.flight_service_url,
    "/api/airlines":      settings.flight_service_url,
    "/api/airports":      settings.flight_service_url,
    "/api/routes":        settings.flight_service_url,
    "/api/search":        settings.search_service_url,
    "/api/bookings":      settings.booking_service_url,
    "/api/payments":      settings.payment_service_url,
    "/api/notifications": settings.notification_service_url,
}


def get_target(path: str) -> str | None:
    for prefix, url in SERVICE_ROUTES.items():
        if path.startswith(prefix):
            return url
    return None


def is_open(path: str) -> bool:
    return any(path.startswith(p) for p in OPEN_PATHS)


@app.get("/health", tags=["Observability"])
async def health():
    return {
        "status": "ok",
        "service": S_NAME,
        "consul_ui": f"http://localhost:8500/ui",
        "grafana": "http://localhost:3000",
        "prometheus": "http://localhost:9090",
    }


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def proxy(
    request: Request,
    full_path: str,
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
):
    path = request.url.path
    target_base = get_target(path)
    if target_base is None:
        raise HTTPException(status_code=404, detail="Route not found")

    user_headers: dict = {}
    if not is_open(path):
        if credentials is None:
            raise HTTPException(status_code=401, detail="Authentication required")
        payload = verify_token(credentials.credentials)
        user_headers = {
            "X-Auth-User-Id": str(payload.get("sub", "")),
            "X-Auth-Email":   payload.get("email", ""),
            "X-Auth-Role":    payload.get("role", "USER"),
        }

    target_url = f"{target_base}{path}"
    if request.url.query:
        target_url += f"?{request.url.query}"

    headers = {k: v for k, v in request.headers.items() if k.lower() != "host"}
    headers.update(user_headers)

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            body = await request.body()
            response = await client.request(
                method=request.method, url=target_url,
                headers=headers, content=body,
            )
        content = response.json() if response.content else None
        return JSONResponse(content=content, status_code=response.status_code)
    except httpx.ConnectError:
        logger.error("Cannot connect to %s", target_url)
        raise HTTPException(status_code=503, detail="Upstream service unavailable")
    except Exception as e:
        logger.error("Proxy error: %s", e)
        raise HTTPException(status_code=500, detail="Internal gateway error")
