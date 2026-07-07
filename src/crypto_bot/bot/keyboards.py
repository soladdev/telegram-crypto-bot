"""Telegram reply keyboard definitions."""

from telegram import KeyboardButton, ReplyKeyboardMarkup

MAIN_KEYBOARD = ReplyKeyboardMarkup(
    [
        [
            KeyboardButton("📊 BTC分析"),
            KeyboardButton("📌 BTC掛單"),
            KeyboardButton("📋 BTC報告"),
        ],
        [
            KeyboardButton("📊 ETH分析"),
            KeyboardButton("📌 ETH掛單"),
            KeyboardButton("📋 ETH報告"),
        ],
        [
            KeyboardButton("📊 SOL分析"),
            KeyboardButton("📌 SOL掛單"),
            KeyboardButton("📋 SOL報告"),
        ],
    ],
    resize_keyboard=True,
    is_persistent=True,
)
