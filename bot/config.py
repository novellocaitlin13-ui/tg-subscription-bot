import os
from dataclasses import dataclass, field


def _ids(raw: str) -> list[int]:
    return [int(x) for x in raw.replace(" ", "").split(",") if x]


@dataclass(frozen=True)
class Config:
    token: str = os.getenv("BOT_TOKEN", "")
    channel_id: int = int(os.getenv("CHANNEL_ID", "0"))
    admin_ids: list[int] = field(
        default_factory=lambda: _ids(os.getenv("ADMIN_IDS", ""))
    )
    price_stars: int = int(os.getenv("PRICE_STARS", "50"))
    period_days: int = 30
    db_path: str = os.getenv("DB_PATH", "subscriptions.db")


config = Config()
