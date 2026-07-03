from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from . import services


def start_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Run the expiry sweep once a day at 00:05."""
    scheduler = AsyncIOScheduler(timezone="UTC")
    scheduler.add_job(
        services.sweep_expired,
        trigger="cron",
        hour=0,
        minute=5,
        args=[bot],
        id="expiry_sweep",
        replace_existing=True,
    )
    scheduler.start()
    return scheduler
