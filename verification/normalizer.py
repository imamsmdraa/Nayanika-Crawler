import ipaddress
import os
from urllib.parse import urlsplit, urlunsplit


MAX_URL_LENGTH = 2048


class URLValidationError(ValueError):
    pass


def normalize_url(raw_url: str) -> tuple[str, str]:
    """Return (normalized URL, domain) or raise URLValidationError."""
    if not isinstance(raw_url, str) or not raw_url.strip():
        raise URLValidationError("URL is required")
    value = raw_url.strip()
    if len(value) > MAX_URL_LENGTH:
        raise URLValidationError("URL exceeds the configured length limit")

    parts = urlsplit(value)
    if parts.scheme.lower() not in {"http", "https"}:
        raise URLValidationError("Only HTTP and HTTPS URLs are supported")
    if not parts.hostname:
        raise URLValidationError("URL hostname is missing")
    if parts.username or parts.password:
        raise URLValidationError("Embedded credentials are not allowed")

    hostname = parts.hostname.rstrip(".").lower()
    try:
        hostname = hostname.encode("idna").decode("ascii").lower()
    except UnicodeError as exc:
        raise URLValidationError("Hostname is not valid IDNA") from exc

    if hostname in {"localhost", "localhost.localdomain"}:
        raise URLValidationError("Localhost URLs are not allowed")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        address = None
    if address is not None:
        raise URLValidationError("IP-address URLs are not allowed")

    port = parts.port
    if port is not None and ((parts.scheme.lower() == "http" and port == 80)
                             or (parts.scheme.lower() == "https" and port == 443)):
        port = None

    if ":" in hostname:
        host = f"[{hostname}]"
    else:
        host = hostname
    netloc = f"{host}:{port}" if port is not None else host
    remove_trailing_slash = os.getenv("NORMALIZE_REMOVE_TRAILING_SLASH", "true").lower() == "true"
    path = parts.path or ""
    if remove_trailing_slash:
        path = "" if path == "/" else path.rstrip("/")
    normalized = urlunsplit((parts.scheme.lower(), netloc, path, parts.query, ""))
    return normalized, hostname
