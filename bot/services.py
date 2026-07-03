"""Subscription logic, kept out of the handlers.

The two things that make this bot correct rather than leaky live here:
issuing single-use invites, and expiring access off stored dates.
"""
from datetime import date, timedelta

from aiogram import Bot

from . import db
from .config import config


async def activate_subscription(bot: Bot, user_id: int) -> str:
    """Extend the user's subscription by one period and hand back a
    fresh single-use invite link."""
    current = await db.get_expiry(user_id)
    start = current if current and current > date.today() else date.today()
    expires_on = start + timedelta(days=config.period_days)

    # member_limit=1 → the link dies the moment one person joins, so it
    # can't be forwarded and reused.
    invite = await bot.create_chat_invite_link(
        chat_id=config.channel_id,
        member_limit=1,
        name=f"sub:{user_id}",
    )
    await db.set_subscription(user_id, expires_on, invite.invite_link)
    return invite.invite_link


async def sweep_expired(bot: Bot) -> int:
    """Remove everyone whose subscription has ended and revoke their link.

    Idempotent: safe to run repeatedly, safe after a restart.
    """
    removed = 0
    for user_id, invite_link in await db.expired_users(date.today()):
        try:
            # ban+unban kicks without a permanent ban, so they can re-subscribe
            await bot.ban_chat_member(config.channel_id, user_id)
            await bot.unban_chat_member(config.channel_id, user_id)
            if invite_link:
                await bot.revoke_chat_invite_link(config.channel_id, invite_link)
        except Exception:
            # a user who already left throws; that's fine, keep going
            pass
        await db.clear_subscription(user_id)
        removed += 1
    return removed
