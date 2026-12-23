import base64
import hashlib
import hmac
import json
import time
from uuid import UUID

import bcrypt

from app.core.config import get_settings
from app.core.errors import ApiError

TOKEN_TTL_SECONDS = 60 * 60 * 24 * 7


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def issue_mock_token(user_id: UUID) -> str:
    settings = get_settings()
    payload = {
        "sub": str(user_id),
        "provider": "mock",
        "exp": int(time.time()) + TOKEN_TTL_SECONDS,
    }
    body = _b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(settings.mock_auth_secret.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    return f"{body}.{signature}"


def read_mock_token(token: str) -> UUID:
    settings = get_settings()
    if settings.auth_provider != "mock":
        raise ApiError(401, "invalid_token", "This server is not accepting development mock tokens.")
    try:
        body, signature = token.split(".", 1)
    except ValueError as exc:
        raise ApiError(401, "invalid_token", "The session token is not valid.") from exc
    expected = hmac.new(settings.mock_auth_secret.encode("utf-8"), body.encode("ascii"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise ApiError(401, "invalid_token", "The session token is not valid.")
    try:
        payload = json.loads(_unb64(body))
        expires = int(payload["exp"])
        user_id = UUID(payload["sub"])
    except (KeyError, ValueError, json.JSONDecodeError) as exc:
        raise ApiError(401, "invalid_token", "The session token is not valid.") from exc
    if payload.get("provider") != "mock" or expires < int(time.time()):
        raise ApiError(401, "invalid_token", "The session token has expired or is not valid.")
    return user_id
