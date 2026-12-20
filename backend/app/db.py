"""Orders in SQLite. Small on purpose: swap for PostgreSQL when you outgrow it."""
from __future__ import annotations

import json
import os
import sqlite3
import time
from contextlib import closing

CATALOG = [
    {"id": "plov", "title": "Plov", "subtitle": "Lamb, carrots, chickpeas", "price": 45000, "emoji": "🍚"},
    {"id": "somsa", "title": "Somsa", "subtitle": "Tandoor, beef", "price": 12000, "emoji": "🥟"},
    {"id": "lagman", "title": "Lagman", "subtitle": "Hand-pulled noodles", "price": 38000, "emoji": "🍜"},
    {"id": "shashlik", "title": "Shashlik", "subtitle": "Two skewers", "price": 32000, "emoji": "🍢"},
    {"id": "non", "title": "Non", "subtitle": "Tandoor bread", "price": 6000, "emoji": "🫓"},
    {"id": "choy", "title": "Green tea", "subtitle": "Teapot, 0.8 l", "price": 9000, "emoji": "🍵"},
]
PRICES = {i["id"]: i["price"] for i in CATALOG}


def connect(path: str) -> sqlite3.Connection:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, "
                "items TEXT NOT NULL, total INTEGER NOT NULL, comment TEXT, created INTEGER NOT NULL)")
    return con


def create_order(path: str, user_id: int, items: dict[str, int], comment: str) -> dict:
    """Prices come from the server, never from the client."""
    clean = {k: int(v) for k, v in items.items() if k in PRICES and 0 < int(v) <= 50}
    if not clean:
        raise ValueError("empty cart")
    total = sum(PRICES[k] * n for k, n in clean.items())
    with closing(connect(path)) as con, con:
        cur = con.execute("INSERT INTO orders (user_id, items, total, comment, created) VALUES (?, ?, ?, ?, ?)",
                          (user_id, json.dumps(clean), total, comment[:500], int(time.time())))
        return {"id": cur.lastrowid, "items": clean, "total": total}


def user_orders(path: str, user_id: int, limit: int = 20) -> list[dict]:
    with closing(connect(path)) as con:
        rows = con.execute("SELECT id, items, total, created FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                           (user_id, limit)).fetchall()
    return [{"id": r[0], "items": json.loads(r[1]), "total": r[2], "created": r[3]} for r in rows]
