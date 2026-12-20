# Telegram Mini App starter

**FastAPI + React + aiogram, with real Telegram auth.** A small café menu that you can rename into your own shop, booking or catalog. One `docker compose up` to run it.

[![CI](https://github.com/IamNotKeen/tg-miniapp-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/IamNotKeen/tg-miniapp-starter/actions/workflows/ci.yml)
![FastAPI](https://img.shields.io/badge/FastAPI-15171A?logo=fastapi&logoColor=FF8A1F)
![React](https://img.shields.io/badge/React_19-15171A?logo=react&logoColor=FF8A1F)
![aiogram](https://img.shields.io/badge/aiogram_3-15171A?logo=telegram&logoColor=FF8A1F)
![License](https://img.shields.io/badge/license-MIT-15171A)

<img src="docs/preview.png" alt="The Mini App in Telegram light and night themes" width="100%">

## What is inside

- **Telegram auth done right.** Every API call carries `initData`; the backend checks the HMAC signature with your bot token and rejects data older than 24 hours. No passwords, no sign-up screen. See [`backend/app/telegram.py`](backend/app/telegram.py).
- **Prices on the server.** The client sends only item ids and counts; totals are calculated by the API, so nobody can buy plov for 1 sum.
- **Feels native.** Telegram's own MainButton and BackButton, haptic feedback, and the user's theme colors through `--tg-theme-*` variables, so it looks right in light, dark and custom themes.
- **Orders reach the owner.** A new order is sent to `ADMIN_CHAT_ID` in Telegram.
- **The bot** answers `/start` with an "Open menu" button and sets the chat menu button.
- **Tests and CI.** pytest for auth and the API, TypeScript build, Docker build on every push.

```
backend/
  app/telegram.py   initData validation
  app/main.py       API: /api/me, /api/catalog, /api/orders
  app/bot.py        aiogram bot
  tests/
frontend/
  src/App.tsx       menu, checkout, done
  src/telegram.ts   typed Telegram.WebApp
docker-compose.yml  api + bot
```

## Run it

1. Create a bot in [@BotFather](https://t.me/BotFather) and copy the token.
2. `cp .env.example .env` and fill in `BOT_TOKEN`, `WEBAPP_URL` (a public HTTPS address) and optionally `ADMIN_CHAT_ID`.
3. Start:

   ```bash
   docker compose up -d --build
   ```

4. In BotFather: `/mybots` → your bot → Bot Settings → Configure Mini App → set the same `WEBAPP_URL`.
5. Open the bot and press **Open menu**.

For a public HTTPS address during development, any tunnel works (for example `cloudflared tunnel --url http://localhost:8000`).

## Develop without Docker

```bash
# API
cd backend && pip install -r requirements-dev.txt
BOT_TOKEN=... uvicorn app.main:app --reload

# frontend with hot reload, /api is proxied to :8000
cd frontend && npm install && npm run dev
```

Outside Telegram the page still opens, draws its own bottom button and explains that ordering needs Telegram.

## Make it yours

- Catalog: `CATALOG` in [`backend/app/db.py`](backend/app/db.py), or load it from your database.
- Payments: plug in Click and Payme with [tolovkit](https://github.com/IamNotKeen/tolovkit), or Telegram Payments.
- Texts and screens: [`frontend/src/App.tsx`](frontend/src/App.tsx).

## License

MIT. Made by [kobzi](https://kobzi.dev/en/), Telegram bots and Mini Apps from Tashkent.
