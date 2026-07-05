from slowapi import Limiter
from slowapi.util import get_remote_address
from starlette.requests import Request

from app.core.config import settings

_TRUSTED_PROXIES = {"127.0.0.1", "::1", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"}


def _ip_in_trusted_network(ip: str) -> bool:
    if ip in _TRUSTED_PROXIES:
        return True
    try:
        parts = ip.split(".")
        if len(parts) == 4:
            first = int(parts[0])
            second = int(parts[1])
            if first == 10:
                return True
            if first == 172 and 16 <= second <= 31:
                return True
            if first == 192 and second == 168:
                return True
    except (ValueError, IndexError):
        pass
    return False


def _get_real_ip(request: Request) -> str:
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ip = forwarded.split(",")[0].strip()
        if not _ip_in_trusted_network(ip) and settings.ENVIRONMENT == "production":
            return ip
        if _ip_in_trusted_network(ip):
            return ip
        return forwarded.split(",")[-1].strip() if "," in forwarded else ip
    return get_remote_address(request)


limiter = Limiter(
    key_func=_get_real_ip,
    default_limits=[f"{settings.RATE_LIMIT_PER_MINUTE}/minute"],
)
