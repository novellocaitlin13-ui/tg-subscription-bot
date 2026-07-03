from datetime import date

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    LabeledPrice,
    Message,
    PreCheckoutQuery,
)

from . import db, services
from .config import config

router = Router()


def buy_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⭐ Subscribe (30 days)", callback_data="buy")]
        ]
    )


@router.message(Command("start"))
async def start(message: Message) -> None:
    await db.upsert_user(message.from_user.id, message.from_user.username)
    expiry = await db.get_expiry(message.from_user.id)
    if expiry and expiry > date.today():
        await message.answer(f"You're subscribed until {expiry:%Y-%m-%d}.")
    else:
        await message.answer(
            "Get access to the private channel for 30 days.",
            reply_markup=buy_keyboard(),
        )


@router.callback_query(F.data == "buy")
async def buy(callback: CallbackQuery) -> None:
    await callback.message.answer_invoice(
        title="Channel subscription",
        description="30 days of access to the private channel.",
        payload=f"sub:{callback.from_user.id}",
        currency="XTR",
        prices=[LabeledPrice(label="30 days", amount=config.price_stars)],
    )
    await callback.answer()


@router.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery) -> None:
    await query.answer(ok=True)


@router.message(F.successful_payment)
async def paid(message: Message) -> None:
    link = await services.activate_subscription(message.bot, message.from_user.id)
    await message.answer(
        "Payment received ✅\nHere is your personal one-time invite link "
        f"(don't share it, it works once):\n{link}"
    )


@router.message(Command("admin"))
async def admin(message: Message) -> None:
    if message.from_user.id not in config.admin_ids:
        return
    active = await db.count_active(date.today())
    await message.answer(f"Active subscribers: {active}")
