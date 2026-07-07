"""Telegram command and message handlers."""

from __future__ import annotations

from telegram import Update
from telegram.ext import ContextTypes

from crypto_bot.analysis import analyze_symbol
from crypto_bot.bot.keyboards import MAIN_KEYBOARD
from crypto_bot.bot.messaging import reply_msg
from crypto_bot.config import EMOJI_PREFIXES, HELP_TEXT, SYMBOL_MAP, TEXT_SUFFIXES
from crypto_bot.signals import (
    format_directional_analysis,
    format_limit_order,
    format_on_demand_report,
)


def get_symbol_from_text(text: str) -> str | None:
    """Extract a supported trading pair from user input."""
    text_upper = text.upper().strip()

    for suffix in TEXT_SUFFIXES:
        text_upper = text_upper.replace(suffix, "").strip()

    for emoji in EMOJI_PREFIXES:
        text_upper = text_upper.replace(emoji, "").strip()

    return SYMBOL_MAP.get(text_upper)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start."""
    welcome = (
        "👋 歡迎使用 ICT/SMC 加密貨幣分析 Bot v6.0\n\n"
        "📊 功能說明：\n"
        "• 自動入場訊號（BTC/ETH/SOL，每 3 分鐘掃描）\n"
        "• 定時盤勢分析（每日 5 次：08:00, 12:00, 17:00, 20:30, 23:30）\n"
        "• 按需詳細報告（輸入幣種名稱）\n"
        "• 即時雙向分析（輸入「BTC分析」）\n"
        "• 掛單建議（輸入「BTC掛單」）\n\n"
        f"{HELP_TEXT}"
    )
    await update.message.reply_text(welcome, reply_markup=MAIN_KEYBOARD)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /help."""
    await update.message.reply_text(HELP_TEXT, reply_markup=MAIN_KEYBOARD)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle free-form user text."""
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    text_upper = text.upper()

    is_analysis = any(token in text for token in ("分析", "ANALYSIS"))
    is_limit = any(token in text for token in ("掛單", "LIMIT"))

    symbol = get_symbol_from_text(text)
    if not symbol:
        await reply_msg(update, f"❓ 未識別的指令：{text}\n\n{HELP_TEXT}")
        return

    coin_name = text_upper
    for token in ("分析", "掛單", "報告", *EMOJI_PREFIXES):
        coin_name = coin_name.replace(token, "")
    coin_name = coin_name.strip()

    await update.message.reply_text(f"⏳ 正在分析 {coin_name}，請稍候...")

    data = analyze_symbol(symbol)
    if not data:
        await reply_msg(update, f"❌ 無法取得 {coin_name} 數據，請稍後再試")
        return

    if is_analysis:
        msg = format_directional_analysis(data)
    elif is_limit:
        msg = format_limit_order(data)
    else:
        msg = format_on_demand_report(data)

    await reply_msg(update, msg)
