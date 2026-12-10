"""Centralized configuration for the SauceDemo automation framework."""

from dataclasses import dataclass
import os


def _parse_bool(value: str | None, default: bool) -> bool:
    """Parse an optional boolean environment variable safely."""
    if value is None:
        return default
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(
        f"Invalid boolean value '{value}'. Expected one of: true/false, 1/0, yes/no, on/off."
    )


def _parse_int(env_name: str, default: str, *, min_value: int) -> int:
    """Parse an integer environment variable enforcing a minimum bound."""
    raw = os.getenv(env_name, default)
    try:
        parsed = int(raw)
    except ValueError as exc:
        raise ValueError(
            f"Environment variable {env_name} must be an integer, got '{raw}'."
        ) from exc
    if parsed < min_value:
        raise ValueError(
            f"Environment variable {env_name} must be >= {min_value}, got {parsed}."
        )
    return parsed


def normalize_base_url(url: str) -> str:
    """Validate and normalize the application base URL."""
    cleaned = url.strip()
    if not cleaned.startswith(("http://", "https://")):
        raise ValueError(
            f"Invalid base URL '{url}'. Expected an http:// or https:// URL."
        )
    return cleaned.rstrip("/") + "/"


@dataclass(frozen=True)
class Settings:
    """Application and browser execution settings.

    Supported slow-motion modes (``SLOW_MO`` in milliseconds):
    - ``0``: Normal execution (default)
    - ``500``: Slow execution
    - ``1000``: Very slow execution
    """

    base_url: str = normalize_base_url(
        os.getenv("SAUCEDEMO_BASE_URL", "https://www.saucedemo.com/")
    )
    browser_name: str = os.getenv("BROWSER", "chromium").strip().lower()
    headless: bool = _parse_bool(os.getenv("HEADLESS"), default=True)
    slow_mo: int = _parse_int("SLOW_MO", "0", min_value=0)
    default_timeout_ms: int = _parse_int("DEFAULT_TIMEOUT_MS", "10000", min_value=1)
    viewport_width: int = _parse_int("VIEWPORT_WIDTH", "1280", min_value=1)
    viewport_height: int = _parse_int("VIEWPORT_HEIGHT", "720", min_value=1)


@dataclass(frozen=True)
class TestCredentials:
    """Public SauceDemo demo account credentials (overridable via env vars)."""

    standard_user: str = os.getenv("SAUCEDEMO_USERNAME", "standard_user")
    locked_out_user: str = os.getenv("SAUCEDEMO_LOCKED_OUT_USER", "locked_out_user")
    password: str = os.getenv("SAUCEDEMO_PASSWORD", "secret_sauce")


settings = Settings()
credentials = TestCredentials()
