"""API for the Mini App. Every request is authorized by Telegram initData."""
from __future__ import annotations

import logging
import os
from typing import Annotated

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import db
from .settings import settings
from .telegram import InitData, InitDataError, validate

log = logging.getLogger("app")
app = FastAPI(title="Telegram Mini App starter", docs_url="/api/docs", openapi_url="/api/openapi.json")


def telegram_user(authorization: Annotated[str | None, Header()] = None) -> InitData:
    if not authorization or not authorization.startswith("tma "):
        raise HTTPException(401, "Open this app from Telegram")
    try:
        return validate(authorization[4:], settings.bot_token, max_age=settings.init_data_max_age)
    except InitDataError as e:
        raise HTTPException(401, "Invalid Telegram data") from e


User = Annotated[InitData, Depends(telegram_user)]


class OrderIn(BaseModel):
    items: dict[str, int] = Field(..., max_length=50)
    comment: str = Field("", max_length=500)


@app.get("/api/health")
def health() -> dict:
    return {"ok": True}


@app.get("/api/me")
def me(tg: User) -> dict:
    u = tg.user
    return {"id": u.id, "first_name": u.first_name, "username": u.username, "language": u.language_code,
            "start_param": tg.start_param}


@app.get("/api/catalog")
def catalog() -> dict:
    return {"items": db.CATALOG, "currency": "UZS"}


@app.post("/api/orders")
async def create_order(body: OrderIn, tg: User) -> dict:
    try:
        order = db.create_order(settings.database, tg.user.id, body.items, body.comment)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    await notify(order, tg)
    return order


@app.get("/api/orders")
def my_orders(tg: User) -> dict:
    return {"items": db.user_orders(settings.database, tg.user.id)}


async def notify(order: dict, tg: InitData) -> None:
    """Tell the owner about the order in Telegram. Failures never break the order."""
    if not (settings.bot_token and settings.admin_chat_id):
        return
    names = {i["id"]: i["title"] for i in db.CATALOG}
    lines = [f"{names[k]} × {n}" for k, n in order["items"].items()]
    who = f"@{tg.user.username}" if tg.user.username else tg.user.first_name
    text = f"New order #{order['id']} from {who}\n" + "\n".join(lines) + f"\nTotal: {order['total']:,} sum".replace(",", " ")
    try:
        async with httpx.AsyncClient(timeout=10) as c:
            await c.post(f"https://api.telegram.org/bot{settings.bot_token}/sendMessage",
                         json={"chat_id": settings.admin_chat_id, "text": text})
    except httpx.HTTPError:
        log.warning("notify failed")


if os.path.isdir(settings.static_dir):  # the built frontend, same origin as the API
    app.mount("/", StaticFiles(directory=settings.static_dir, html=True), name="static")
