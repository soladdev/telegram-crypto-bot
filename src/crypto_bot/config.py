"""Application configuration and constants."""

from __future__ import annotations

import os
from datetime import timezone, timedelta

HKT = timezone(timedelta(hours=8))

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = int(os.environ.get("TELEGRAM_CHAT_ID", "0"))

AUTO_SCAN_SYMBOLS = ("BTCUSDT", "ETHUSDT", "SOLUSDT")

SCHEDULED_TIMES: tuple[tuple[int, int, str], ...] = (
    (8, 0, "早盤"),
    (12, 0, "午盤"),
    (17, 0, "歐洲盤"),
    (20, 30, "美盤"),
    (23, 30, "深夜盤"),
)

SYMBOL_MAP: dict[str, str] = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
    "SOL": "SOLUSDT",
    "BNB": "BNBUSDT",
    "XRP": "XRPUSDT",
    "ADA": "ADAUSDT",
    "DOGE": "DOGEUSDT",
    "AVAX": "AVAXUSDT",
    "DOT": "DOTUSDT",
    "MATIC": "MATICUSDT",
    "LINK": "LINKUSDT",
    "UNI": "UNIUSDT",
    "ATOM": "ATOMUSDT",
    "LTC": "LTCUSDT",
    "BCH": "BCHUSDT",
}

TEXT_SUFFIXES = ("分析", "掛單", "報告", "LIMIT", "ANALYSIS", "REPORT")
EMOJI_PREFIXES = ("📊", "📌", "📋")

SIGNAL_DEDUP_SECONDS = 1800
SIGNAL_SCAN_INTERVAL = 180
SCHEDULE_CHECK_INTERVAL = 60
MESSAGE_CLEANUP_INTERVAL = 3600
MESSAGE_RETENTION_HOURS = 48
API_THROTTLE_SECONDS = 2

HELP_TEXT = (
    "📱 其他幣種查詢：直接輸入幣種名稱\n"
    "例如：BNB、XRP、ADA、DOGE、AVAX\n"
    "加上「分析」→ 雙向情景分析\n"
    "加上「掛單」→ 掛單建議\n"
    "（不加後綴）→ 詳細報告"
)
