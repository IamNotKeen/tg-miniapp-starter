"""The bot: /start answers with a button that opens the Mini App."""
from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, MenuButtonWebApp, Message, WebAppInfo

from .settings import settings

dp = Dispatcher()


def open_app_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Open menu", web_app=WebAppInfo(url=settings.webapp_url))]])


@dp.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Hi! Order in two taps: open the menu below.", reply_markup=open_app_kb())


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    bot = Bot(settings.bot_token)
    await bot.set_chat_menu_button(menu_button=MenuButtonWebApp(text="Menu", web_app=WebAppInfo(url=settings.webapp_url)))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
