# Telegram Subscription Bot

An **aiogram 3.x** bot that sells access to a private channel: it takes a
subscription, issues a **one-time invite link**, and automatically removes
members when their subscription runs out.

The interesting part of a bot like this isn't taking the payment — it's making
sure access lives exactly as long as it's paid for, and that a single invite
link can't be passed around. That's where these bots usually leak, so that's
what this one is built around.

## What it does

- `/start` → shows plans, tracks the user in SQLite.
- On subscription → issues a **single-use** invite (`member_limit=1`) that burns
  after the first join, so the link can't be shared.
- Stores each subscription's expiry date.
- A background **APScheduler** job runs daily: anyone past their expiry is
  removed from the channel and their invite is revoked — no one stays for free.
- `/admin` → grant days / view basic stats (restricted by Telegram ID).

## Stack

- Python 3.11+, aiogram 3.x (async)
- SQLite (aiosqlite)
- APScheduler for expiry sweeps

## Run

```bash
cp .env.example .env      # fill BOT_TOKEN, CHANNEL_ID, ADMIN_IDS
pip install -r requirements.txt
python -m bot.main
```

## Design notes

- **One-time invites**: links are created per user with `member_limit=1` and
  revoked on expiry, so a leaked link is useless.
- **Expiry is data, not a timer**: the expiry date lives in the DB; the daily
  sweep is idempotent and survives restarts — no in-memory countdown to lose.
- **Handlers stay thin**: subscription logic sits in `services`, so the bot
  layer just wires Telegram events to it.

## Structure

```
bot/
  main.py         # startup, dispatcher, scheduler wiring
  config.py       # env-driven settings
  db.py           # aiosqlite access layer
  services.py     # subscription / invite / expiry logic
  handlers.py     # /start, buy, /admin
  scheduler.py    # daily expiry sweep
```
