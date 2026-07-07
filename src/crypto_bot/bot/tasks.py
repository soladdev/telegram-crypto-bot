"""Background jobs for signal scanning, scheduled analysis, and cleanup."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta

from crypto_bot.analysis import analyze_symbol
from crypto_bot.bot.messaging import last_signal, message_log, send_msg
from crypto_bot.config import (
    API_THROTTLE_SECONDS,
    AUTO_SCAN_SYMBOLS,
    CHAT_ID,
    HKT,
    MESSAGE_CLEANUP_INTERVAL,
    MESSAGE_RETENTION_HOURS,
    SCHEDULE_CHECK_INTERVAL,
    SCHEDULED_TIMES,
    SIGNAL_DEDUP_SECONDS,
    SIGNAL_SCAN_INTERVAL,
)
from crypto_bot.signals import (
    format_auto_signal,
    format_directional_analysis,
    generate_auto_signal,
)

logger = logging.getLogger(__name__)


def is_duplicate_signal(symbol: str, direction: str) -> bool:
    """Return True when the same direction was sent within the dedup window."""
    previous = last_signal.get(symbol)
    if not previous:
        return False

    last_dir, last_time = previous
    if last_dir != direction:
        return False

    elapsed = (datetime.now(HKT) - last_time).total_seconds()
    return elapsed < SIGNAL_DEDUP_SECONDS


async def signal_scan_loop(bot) -> None:
    """Scan configured symbols every few minutes for entry signals."""
    logger.info("Auto signal scan started (every %s seconds)", SIGNAL_SCAN_INTERVAL)

    while True:
        try:
            for symbol in AUTO_SCAN_SYMBOLS:
                data = analyze_symbol(symbol)
                if not data:
                    continue

                signal = generate_auto_signal(data)
                if signal is None:
                    continue

                if is_duplicate_signal(symbol, signal["direction"]):
                    continue

                last_signal[symbol] = (signal["direction"], datetime.now(HKT))
                await send_msg(bot, format_auto_signal(signal))
                logger.info("Signal sent: %s %s", symbol, signal["direction"])
                await asyncio.sleep(API_THROTTLE_SECONDS)

        except Exception as exc:
            logger.error("Signal scan error: %s", exc)

        await asyncio.sleep(SIGNAL_SCAN_INTERVAL)


async def scheduled_analysis_loop(bot) -> None:
    """Send scheduled BTC analysis at fixed HKT times."""
    logger.info("Scheduled analysis started")
    sent_today: set[tuple[int, int]] = set()
    last_date = None

    while True:
        try:
            now_hkt = datetime.now(HKT)
            today = now_hkt.date()

            if last_date != today:
                sent_today.clear()
                last_date = today

            current_time = (now_hkt.hour, now_hkt.minute)
            for hour, minute, session in SCHEDULED_TIMES:
                key = (hour, minute)
                if current_time == key and key not in sent_today:
                    data = analyze_symbol("BTCUSDT")
                    if data:
                        await send_msg(
                            bot,
                            format_directional_analysis(data, session_label=session),
                        )
                        sent_today.add(key)
                        logger.info("Scheduled analysis sent: %s", session)

        except Exception as exc:
            logger.error("Scheduled analysis error: %s", exc)

        await asyncio.sleep(SCHEDULE_CHECK_INTERVAL)


async def message_cleanup_loop(bot) -> None:
    """Delete bot messages older than the retention window."""
    logger.info("Message cleanup started (%s hours)", MESSAGE_RETENTION_HOURS)

    while True:
        try:
            cutoff = datetime.now(HKT) - timedelta(hours=MESSAGE_RETENTION_HOURS)
            stale = [(msg_id, sent_at) for msg_id, sent_at in message_log if sent_at < cutoff]

            for msg_id, _ in stale:
                try:
                    await bot.delete_message(chat_id=CHAT_ID, message_id=msg_id)
                    await asyncio.sleep(0.5)
                except Exception:
                    pass

            message_log[:] = [(msg_id, sent_at) for msg_id, sent_at in message_log if sent_at >= cutoff]

            if stale:
                logger.info("Cleaned up %s old messages", len(stale))

        except Exception as exc:
            logger.error("Message cleanup error: %s", exc)

        await asyncio.sleep(MESSAGE_CLEANUP_INTERVAL)
