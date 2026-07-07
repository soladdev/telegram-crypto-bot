"""Application entry point and Telegram bot wiring."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from crypto_bot.bot.handlers import cmd_help, cmd_start, handle_message
from crypto_bot.bot.messaging import send_msg
from crypto_bot.bot.tasks import (
    message_cleanup_loop,
    scheduled_analysis_loop,
    signal_scan_loop,
)
from crypto_bot.config import BOT_TOKEN, HKT

logger = logging.getLogger(__name__)


async def post_init(app: Application) -> None:
    """Start background jobs after the bot is initialized."""
    bot = app.bot

    asyncio.create_task(signal_scan_loop(bot))
    asyncio.create_task(scheduled_analysis_loop(bot))
    asyncio.create_task(message_cleanup_loop(bot))

    now_str = datetime.now(HKT).strftime("%m-%d %H:%M HKT")
    await send_msg(
        bot,
        f"✅ Bot v6.0 已啟動 [{now_str}]\n"
        f"• 自動訊號掃描：BTC/ETH/SOL（每 3 分鐘）\n"
        f"• 定時分析：08:00, 12:00, 17:00, 20:30, 23:30\n"
        f"• 按鈕目錄已啟用",
    )
    logger.info("Bot v6.0 startup complete")


def main() -> None:
    """Run the Telegram bot."""
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )

    if not BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN is not set")
        return

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Starting bot...")
    app.run_polling(
        allowed_updates=["message"],
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()
