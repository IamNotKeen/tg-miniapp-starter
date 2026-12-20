from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    bot_token: str = os.environ.get("BOT_TOKEN", "")
    webapp_url: str = os.environ.get("WEBAPP_URL", "")
    admin_chat_id: int = int(os.environ.get("ADMIN_CHAT_ID", "0") or 0)
    init_data_max_age: int = int(os.environ.get("INIT_DATA_MAX_AGE", str(24 * 3600)))
    database: str = os.environ.get("DATABASE", "data/app.sqlite3")
    static_dir: str = os.environ.get("STATIC_DIR", "../frontend/dist")


settings = Settings()
