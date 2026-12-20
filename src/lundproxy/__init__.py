"""Local configuration for LundProxy HTTP and HTTPS gateways. No network calls."""

import re
from dataclasses import dataclass, field
from ipaddress import ip_address
from urllib.parse import quote

__all__ = ["Proxy", "gateway"]

_REGIONS = {"us": "us", "as": "as", "asia": "as", "eu": "eu"}
_DOMAINS = {"rotating": "proxy", "premium": "residential", "bandwidth-threads": "proxy"}


def gateway(product: str, region: str) -> str:
    """Return a regional entry hostname, not an exit-country setting."""
    try:
        prefix = _REGIONS[region.lower()]
        domain = _DOMAINS[product.lower()]
    except (AttributeError, KeyError):
        raise ValueError(
            "Use rotating, premium or bandwidth-threads with us, as or eu. "
            "For dedicated ports use the exact host from your order."
        ) from None
    return f"{prefix}.{domain}.lundproxy.com"


def _host(host: str) -> str:
    if not isinstance(host, str) or not host or len(host) > 253:
        raise ValueError("Provide a hostname or IP address without credentials.")
    if ":" in host:
        try:
            if "%" not in host:
                return f"[{ip_address(host)}]"
        except ValueError:
            pass
        raise ValueError("Provide a bare IPv6 address without brackets or port.")
    if not all(re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
               for label in host.split(".")):
        raise ValueError("Provide only a hostname or address, not a URL.")
    return host.lower()


@dataclass(frozen=True, slots=True)
class Proxy:
    """Pass raw proxy credentials, or omit both for an allowlisted IP."""

    host: str
    port: int
    username: str | None = field(default=None, repr=False)
    password: str | None = field(default=None, repr=False)
    scheme: str = "http"

    def __post_init__(self):
        _host(self.host)
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValueError("Provide the assigned port as an integer from 1 to 65535.")
        if self.scheme not in ("http", "https"):
            raise ValueError("Use http or https for the gateway.")
        if self.username is None and self.password is None:
            return
        for value in (self.username, self.password):
            if not isinstance(value, str) or not value or not value.isprintable():
                raise ValueError("Provide both proxy credentials or omit both.")
        if ":" in self.username:
            raise ValueError("HTTP proxy usernames cannot contain a colon.")

    @property
    def server(self) -> str:
        """Return the credential-free server URL."""
        return f"{self.scheme}://{_host(self.host)}:{self.port}"

    @property
    def url(self) -> str:
        """Return a sensitive URL for clients such as HTTPX; do not log it."""
        if self.username is None:
            return self.server
        auth = f"{quote(self.username, safe='')}:{quote(self.password, safe='')}"
        return f"{self.scheme}://{auth}@{_host(self.host)}:{self.port}"

    def requests(self) -> dict[str, str]:
        """Return a Requests proxies mapping for both destination schemes."""
        return {"http": self.url, "https": self.url}

    def playwright(self) -> dict[str, str]:
        """Playwright expects server and unescaped credentials separately."""
        args = {"server": self.server}
        if self.username is not None:
            args.update(username=self.username, password=self.password)
        return args
