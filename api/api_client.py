"""Reusable synchronous HTTP API client built on requests.Session."""

import logging
from typing import Any
from urllib.parse import urljoin

import requests
from requests.auth import HTTPBasicAuth

from config.settings import normalize_base_url

logger = logging.getLogger(__name__)

SENSITIVE_HEADER_NAMES = frozenset(
    {
        "authorization",
        "proxy-authorization",
        "x-api-key",
        "x-auth-token",
        "cookie",
        "set-cookie",
    }
)


class APIClient:
    """Reusable HTTP client supporting GET, POST, PUT, PATCH, DELETE, and auth."""

    def __init__(
        self,
        base_url: str,
        timeout: int | float = 10,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError(f"API timeout must be > 0, got {timeout}.")
        self.base_url: str = normalize_base_url(base_url)
        self.timeout: int | float = timeout
        self.session: requests.Session = requests.Session()
        if default_headers:
            self.session.headers.update(default_headers)

    def __enter__(self) -> "APIClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()

    def close(self) -> None:
        """Close the underlying requests.Session cleanly."""
        self.session.close()

    def set_bearer_token(self, token: str) -> None:
        """Configure a Bearer Authorization header on the session."""
        if not token or not token.strip():
            raise ValueError("Bearer token must not be empty.")
        self.session.headers["Authorization"] = f"Bearer {token.strip()}"
        logger.info("Configured Bearer authentication header (value redacted)")

    def set_basic_auth(self, username: str, password: str) -> None:
        """Configure HTTP Basic authentication on the session."""
        if not username:
            raise ValueError("Basic auth username must not be empty.")
        self.session.auth = HTTPBasicAuth(username, password)
        logger.info("Configured HTTP Basic authentication for user '%s'", username)

    def set_headers(self, headers: dict[str, str]) -> None:
        """Add or update custom default headers on the session."""
        self.session.headers.update(headers)
        logger.info("Updated session headers: %s", self.redact_headers(headers))

    def clear_auth(self) -> None:
        """Remove Authorization header and basic auth credentials from the session."""
        self.session.headers.pop("Authorization", None)
        self.session.auth = None
        logger.info("Cleared authentication credentials from API session")

    @staticmethod
    def redact_headers(headers: dict[str, Any]) -> dict[str, Any]:
        """Return a copy of headers with Authorization and sensitive values redacted."""
        redacted: dict[str, Any] = {}
        for key, value in headers.items():
            if str(key).strip().lower() in SENSITIVE_HEADER_NAMES:
                redacted[key] = "***REDACTED***"
            else:
                redacted[key] = value
        return redacted

    def _build_url(self, endpoint: str) -> str:
        """Resolve an endpoint path or full URL against base_url."""
        cleaned = endpoint.strip()
        if cleaned.startswith(("http://", "https://")):
            return cleaned
        return urljoin(self.base_url, cleaned.lstrip("/"))

    def request(
        self,
        method: str,
        endpoint: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any = None,
        data: Any = None,
        headers: dict[str, str] | None = None,
        timeout: int | float | None = None,
        allow_redirects: bool = True,
    ) -> requests.Response:
        """Send an HTTP request and log redacted request/response details."""
        normalized_method = method.strip().upper()
        url = self._build_url(endpoint)
        effective_timeout = self.timeout if timeout is None else timeout
        if effective_timeout <= 0:
            raise ValueError(f"Request timeout must be > 0, got {effective_timeout}.")

        merged_headers: dict[str, str] = {
            str(k): str(v) for k, v in self.session.headers.items()
        }
        if headers:
            merged_headers.update(headers)

        logger.info(
            "API %s %s | headers=%s",
            normalized_method,
            url,
            self.redact_headers(merged_headers),
        )

        response = self.session.request(
            method=normalized_method,
            url=url,
            params=params,
            json=json,
            data=data,
            headers=headers,
            timeout=effective_timeout,
            allow_redirects=allow_redirects,
        )
        logger.info(
            "API %s %s -> %d (%s)",
            normalized_method,
            url,
            response.status_code,
            response.headers.get("Content-Type", "unknown"),
        )
        return response

    def get(self, endpoint: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP GET request."""
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP POST request."""
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP PUT request."""
        return self.request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP PATCH request."""
        return self.request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> requests.Response:
        """Send an HTTP DELETE request."""
        return self.request("DELETE", endpoint, **kwargs)
