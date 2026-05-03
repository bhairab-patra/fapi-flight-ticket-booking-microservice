"""
Consul Service Registration Client
===================================
Each microservice calls register_service() on startup and
deregister_service() on shutdown.  Consul then:
  • Exposes a live service catalog at http://localhost:8500/ui
  • Runs HTTP health checks every 10 s
  • Marks services passing/warning/critical automatically
  • Allows other services to discover peers via Consul DNS or API
"""
import logging
import socket
import httpx

logger = logging.getLogger(__name__)


async def register_service(
    consul_host: str,
    consul_port: int,
    service_name: str,
    service_port: int,
    service_id: str | None = None,
    tags: list[str] | None = None,
) -> None:
    """Register this service instance with Consul."""
    sid = service_id or f"{service_name}-{service_port}"
    # Resolve container/host IP so health-check URL is reachable
    try:
        host_ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        host_ip = "127.0.0.1"

    payload = {
        "ID": sid,
        "Name": service_name,
        "Address": host_ip,
        "Port": service_port,
        "Tags": tags or ["fastapi", "fbms"],
        "Check": {
            "HTTP": f"http://{host_ip}:{service_port}/health",
            "Interval": "10s",
            "Timeout": "5s",
            "DeregisterCriticalServiceAfter": "30s",
        },
        "Meta": {
            "version": "1.0.0",
            "framework": "fastapi",
        },
    }

    url = f"http://{consul_host}:{consul_port}/v1/agent/service/register"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.put(url, json=payload)
            resp.raise_for_status()
        logger.info("Registered '%s' (id=%s) with Consul", service_name, sid)
    except Exception as exc:
        logger.warning("Could not register with Consul: %s", exc)


async def deregister_service(
    consul_host: str,
    consul_port: int,
    service_id: str,
) -> None:
    """Deregister this service instance from Consul on shutdown."""
    url = f"http://{consul_host}:{consul_port}/v1/agent/service/deregister/{service_id}"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.put(url)
            resp.raise_for_status()
        logger.info("Deregistered service id='%s' from Consul", service_id)
    except Exception as exc:
        logger.warning("Could not deregister from Consul: %s", exc)


async def get_service_url(
    consul_host: str,
    consul_port: int,
    service_name: str,
) -> str | None:
    """
    Discover a healthy service instance from Consul catalog.
    Returns 'http://<address>:<port>' or None if not found.
    This is the Python equivalent of Spring Cloud's @FeignClient(name=...)
    with load-balanced lb:// URIs.
    """
    url = f"http://{consul_host}:{consul_port}/v1/health/service/{service_name}?passing=true"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            entries = resp.json()
            if entries:
                svc = entries[0]["Service"]
                addr = svc.get("Address") or "127.0.0.1"
                port = svc["Port"]
                return f"http://{addr}:{port}"
    except Exception as exc:
        logger.warning("Consul service lookup failed for '%s': %s", service_name, exc)
    return None
