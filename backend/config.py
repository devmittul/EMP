from datetime import timedelta
import os
from pathlib import Path


def _load_env():
    """Load environment variables from backend/.env without overriding OS env."""
    env_path = Path(__file__).resolve().parent / ".env"

    try:
        from dotenv import load_dotenv
        load_dotenv(env_path)
        return
    except ImportError:
        pass

    if not env_path.is_file():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        os.environ.setdefault(key, value)


_load_env()


def _get_required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise RuntimeError(
            f"{name} environment variable is required. "
            "Set it in backend/.env or your deployment environment."
        )
    return value


def _get_bool_env(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ("1", "true", "yes", "on")


def _get_int_env(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return int(raw.strip())


def _get_list_env(name: str, default: list[str]) -> list[str]:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


class Config:
    DEBUG = _get_bool_env("FLASK_DEBUG", False)
    FLASK_HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
    FLASK_PORT = _get_int_env("FLASK_PORT", 5000)

    JWT_SECRET_KEY = _get_required_env("JWT_SECRET_KEY")
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY") or JWT_SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=_get_int_env("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", 60)
    )

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///examination.db")

    CORS_ORIGINS = _get_list_env(
        "CORS_ORIGINS",
        ["http://localhost:5173", "http://127.0.0.1:5173"],
    )

    ADMIN_NAME = os.environ.get("ADMIN_NAME", "admin")
    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD")

    MAIL_SERVER = os.environ.get("MAIL_SERVER", "smtp.gmail.com")
    MAIL_PORT = _get_int_env("MAIL_PORT", 587)
    MAIL_USE_TLS = _get_bool_env("MAIL_USE_TLS", True)
    MAIL_USE_SSL = _get_bool_env("MAIL_USE_SSL", False)
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.environ.get("MAIL_DEFAULT_SENDER") or MAIL_USERNAME

    CACHE_REDIS_URL = os.environ.get("CACHE_REDIS_URL", "redis://localhost:6379/2")
    CACHE_DEFAULT_TIMEOUT = _get_int_env("CACHE_DEFAULT_TIMEOUT", 300)
    CACHE_TTL_ADMIN_EXAMINATIONS = _get_int_env("CACHE_TTL_ADMIN_EXAMINATIONS", 300)
    CACHE_TTL_STUDENT_EXAMINATIONS = _get_int_env("CACHE_TTL_STUDENT_EXAMINATIONS", 300)
    CACHE_TTL_STUDENT_SLOTS = _get_int_env("CACHE_TTL_STUDENT_SLOTS", 120)
    CACHE_TTL_ADMIN_RUBRICS = _get_int_env("CACHE_TTL_ADMIN_RUBRICS", 600)
    CACHE_KEY_PREFIX = os.environ.get("CACHE_KEY_PREFIX", "emp:v1")

    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
    APP_TIMEZONE = os.environ.get("APP_TIMEZONE", "Asia/Kolkata")
