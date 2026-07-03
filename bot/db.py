"""Tiny async data layer over SQLite.

One table: users, keyed by Telegram id, holding the subscription expiry.
Expiry is stored as an ISO date string so the daily sweep is a plain compare.
"""
from datetime import date

import aiosqlite

from .config import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id     INTEGER PRIMARY KEY,
    username    TEXT,
    expires_on  TEXT,          -- ISO date, NULL = no active subscription
    invite_link TEXT
);
"""


async def init() -> None:
    async with aiosqlite.connect(config.db_path) as db:
        await db.execute(SCHEMA)
        await db.commit()


async def upsert_user(user_id: int, username: str | None) -> None:
    async with aiosqlite.connect(config.db_path) as db:
        await db.execute(
            "INSERT INTO users (user_id, username) VALUES (?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET username = excluded.username",
            (user_id, username),
        )
        await db.commit()


async def set_subscription(user_id: int, expires_on: date, invite: str) -> None:
    async with aiosqlite.connect(config.db_path) as db:
        await db.execute(
            "UPDATE users SET expires_on = ?, invite_link = ? WHERE user_id = ?",
            (expires_on.isoformat(), invite, user_id),
        )
        await db.commit()


async def get_expiry(user_id: int) -> date | None:
    async with aiosqlite.connect(config.db_path) as db:
        async with db.execute(
            "SELECT expires_on FROM users WHERE user_id = ?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
    if row and row[0]:
        return date.fromisoformat(row[0])
    return None


async def expired_users(today: date) -> list[tuple[int, str | None]]:
    """Users whose subscription ended on or before `today`."""
    async with aiosqlite.connect(config.db_path) as db:
        async with db.execute(
            "SELECT user_id, invite_link FROM users "
            "WHERE expires_on IS NOT NULL AND expires_on <= ?",
            (today.isoformat(),),
        ) as cur:
            return await cur.fetchall()


async def clear_subscription(user_id: int) -> None:
    async with aiosqlite.connect(config.db_path) as db:
        await db.execute(
            "UPDATE users SET expires_on = NULL, invite_link = NULL "
            "WHERE user_id = ?",
            (user_id,),
        )
        await db.commit()


async def count_active(today: date) -> int:
    async with aiosqlite.connect(config.db_path) as db:
        async with db.execute(
            "SELECT COUNT(*) FROM users WHERE expires_on > ?", (today.isoformat(),)
        ) as cur:
            row = await cur.fetchone()
    return row[0] if row else 0
