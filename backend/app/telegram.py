"""Check that a request really comes from your Mini App.

Telegram passes ``initData`` to the Mini App: a query string signed with your bot token.
The frontend sends it in every request (``Authorization: tma <initData>``) and the
backend checks the signature before trusting the user id.

Spec: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
"""
from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from urllib.parse import parse_qsl


class InitDataError(ValueError):
    pass


@dataclass(frozen=True)
class TelegramUser:
    id: int
    first_name: str
    last_name: str | None = None
    username: str | None = None
    language_code: str | None = None
    is_premium: bool = False


@dataclass(frozen=True)
class InitData:
    user: TelegramUser
    auth_date: int
    query_id: str | None
    start_param: str | None
    raw: dict[str, str]


def sign(fields: dict[str, str], bot_token: str) -> str:
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()) if k not in ("hash", "signature"))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    return hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()


def validate(init_data: str, bot_token: str, *, max_age: int = 24 * 3600, now: float | None = None) -> InitData:
    """Return the parsed data or raise :class:`InitDataError`.

    ``max_age`` limits how old the data may be, so a leaked initData stops working.
    """
    if not init_data or not bot_token:
        raise InitDataError("empty init data")
    fields = dict(parse_qsl(init_data, keep_blank_values=True, strict_parsing=False))
    got = fields.get("hash", "")
    if not got or not hmac.compare_digest(sign(fields, bot_token), got):
        raise InitDataError("bad signature")
    try:
        auth_date = int(fields.get("auth_date", "0"))
    except ValueError as e:
        raise InitDataError("bad auth_date") from e
    if max_age and (now or time.time()) - auth_date > max_age:
        raise InitDataError("init data expired")
    try:
        u = json.loads(fields.get("user") or "{}")
        user = TelegramUser(id=int(u["id"]), first_name=str(u.get("first_name") or ""),
                            last_name=u.get("last_name"), username=u.get("username"),
                            language_code=u.get("language_code"), is_premium=bool(u.get("is_premium")))
    except (ValueError, KeyError, TypeError) as e:
        raise InitDataError("no user") from e
    return InitData(user=user, auth_date=auth_date, query_id=fields.get("query_id"),
                    start_param=fields.get("start_param"), raw=fields)
