"""Telegram Mini App initData HMAC-SHA256 verification."""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from typing import Any
from urllib.parse import parse_qsl


class InitDataError(ValueError):
    """Raised when Telegram WebApp initData is missing or invalid."""


def verify_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86_400,
) -> dict[str, Any]:
    """Validate Telegram WebApp initData and return the parsed payload (including user dict)."""
    if not init_data or not bot_token:
        raise InitDataError("Missing initData or bot token")

    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise InitDataError("Missing hash in initData")

    data_check_string = "\n".join(
        f"{key}={pairs[key]}" for key in sorted(pairs.keys())
    )
    secret_key = hmac.new(
        b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256
    ).digest()
    calculated_hash = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise InitDataError("Invalid initData signature")

    auth_date_raw = pairs.get("auth_date")
    if not auth_date_raw or not auth_date_raw.isdigit():
        raise InitDataError("Missing or invalid auth_date")

    if max_age_seconds > 0 and (time.time() - int(auth_date_raw)) > max_age_seconds:
        raise InitDataError("initData has expired")

    user_raw = pairs.get("user")
    if not user_raw:
        raise InitDataError("Missing user object in initData")

    try:
        user = json.loads(user_raw)
    except json.JSONDecodeError as exc:
        raise InitDataError("Malformed user JSON in initData") from exc

    if not isinstance(user, dict) or "id" not in user:
        raise InitDataError("User id missing in initData")

    return {"user": user, "auth_date": int(auth_date_raw), "raw": pairs}
