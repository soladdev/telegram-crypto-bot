"""Shared Telegram messaging helpers and runtime state."""

from __future__ import annotations

import logging
from datetime import datetime

from telegram import Update

from crypto_bot.bot.keyboards import MAIN_KEYBOARD
from crypto_bot.config import CHAT_ID, HKT

logger = logging.getLogger(__name__)

message_log: list[tuple[int, datetime]] = []
last_signal: dict[str, tuple[str, datetime]] = {}


async def send_msg(bot, text: str, parse_mode: str | None = None) -> int | None:
    """Send a message to the configured chat and track it for cleanup."""
    try:
        msg = await bot.send_message(
            chat_id=CHAT_ID,
            text=text,
            parse_mode=parse_mode,
        )
        message_log.append((msg.message_id, datetime.now(HKT)))
        return msg.message_id
    except Exception as exc:
        logger.error("Failed to send message: %s", exc)
        return None


async def reply_msg(update: Update, text: str) -> None:
    """Reply to a user message and track it for cleanup."""
    try:
        msg = await update.message.reply_text(
            text,
            reply_markup=MAIN_KEYBOARD,
        )
        message_log.append((msg.message_id, datetime.now(HKT)))
    except Exception as exc:
        logger.error("Failed to reply to message: %s", exc)
