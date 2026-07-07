# Crypto Bot

Telegram bot for ICT/SMC-style cryptocurrency market analysis. It scans Binance public market data, scores key zones across multiple timeframes, and delivers entry signals, scheduled briefings, on-demand reports, and limit-order suggestions in Traditional Chinese.

## Features

| Feature | Description |
| --- | --- |
| Auto entry signals | Scans BTC, ETH, and SOL every 3 minutes for 3M MSS-confirmed setups |
| Scheduled analysis | Sends BTC dual-scenario analysis at 08:00, 12:00, 17:00, 20:30, and 23:30 HKT |
| On-demand reports | Type a symbol (e.g. `BNB`) for a detailed level map |
| Directional analysis | Type `BTC分析` for bullish/bearish scenario breakdown |
| Limit orders | Type `BTC掛單` for scored entry, SL, and TP suggestions |
| Persistent keyboard | Quick-access buttons for BTC, ETH, and SOL |
| Message cleanup | Automatically deletes bot messages older than 48 hours |

## Architecture

```text
Telegram Bot (python-telegram-bot)
        │
        ├── Handlers ──► User commands & keyboard input
        ├── Tasks ─────► Signal scan / scheduled analysis / cleanup
        └── Analysis ──► Binance klines → ICT/SMC scoring → formatted output
```

Analysis pipeline:

1. Fetch 4H, 1H, 15M, and 3M klines from Binance public endpoints (with fallbacks)
2. Detect order blocks, FVGs, fib levels, EQH/EQL, and session levels
3. Score overlapping key zones on the 15M framework
4. Confirm entries with 3M market structure shift (MSS)
5. Derive SL/TP from structure and risk-reward rules

## Project Structure

```text
crypto-bot/
├── README.md
├── requirements.txt
├── Procfile                 # Heroku-style process definition
├── railpack.toml            # Railpack deploy config
├── start.sh                 # Local / container startup script
└── src/
    └── crypto_bot/
        ├── __main__.py      # `python -m crypto_bot` entry point
        ├── app.py           # Bot wiring and startup
        ├── config.py        # Environment variables and constants
        ├── analysis/
        │   └── engine.py    # Market data + ICT/SMC analysis engine
        ├── signals/
        │   └── service.py   # Signal generation and message formatting
        └── bot/
            ├── handlers.py  # /start, /help, and text handlers
            ├── keyboards.py # Persistent reply keyboard
            ├── messaging.py # Send/reply helpers and message log
            └── tasks.py     # Background scan, schedule, and cleanup loops
```

## Requirements

- Python 3.11+
- Telegram Bot Token
- Target Telegram chat ID

## Environment Variables

| Variable | Required | Description |
| --- | --- | --- |
| `TELEGRAM_BOT_TOKEN` | Yes | Bot token from [@BotFather](https://t.me/BotFather) |
| `TELEGRAM_CHAT_ID` | Yes | Numeric chat ID that receives alerts and reports |

Example:

```bash
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="123456789"
```

## Local Setup

```bash
git clone <repository-url>
cd crypto-bot

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
export PYTHONPATH="$(pwd)/src"
python -m crypto_bot
```

Or use the startup script:

```bash
bash start.sh
```

## Deployment

### Railpack

`railpack.toml` runs `bash start.sh`, which installs dependencies and starts the bot with the correct `PYTHONPATH`.

### Heroku / Procfile

The `Procfile` starts the worker with:

```bash
PYTHONPATH=src python -m crypto_bot
```

Set `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in your platform environment.

## Usage

1. Start the bot and send `/start` in Telegram.
2. Use the persistent keyboard or type commands directly:

| Input | Result |
| --- | --- |
| `BTC` | Detailed level report |
| `BTC分析` | Dual-scenario directional analysis |
| `BTC掛單` | Limit order suggestion |
| `BTC報告` | Detailed report (same as symbol-only) |
| `/help` | Command reference |

Supported symbols include BTC, ETH, SOL, BNB, XRP, ADA, DOGE, AVAX, DOT, MATIC, LINK, UNI, ATOM, LTC, and BCH.

## Disclaimer

This project is for educational and informational purposes only. It does not execute trades and does not constitute financial advice. Cryptocurrency trading involves substantial risk. Always do your own research and manage risk appropriately.

## License

Private project. All rights reserved unless otherwise specified by the repository owner.
