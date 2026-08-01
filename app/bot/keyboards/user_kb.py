"""Inline keyboards shown to regular users."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.texts import messages as t
from app.config import get_settings

settings = get_settings()


def home_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_GET_CONFIG, callback_data="get_config")],
            [InlineKeyboardButton(text=t.BTN_TIME_LEFT, callback_data="time_left")],
            [InlineKeyboardButton(text=t.BTN_INVITE, callback_data="invite_link")],
            [
                InlineKeyboardButton(text=t.BTN_CHANNEL, url=settings.channel_link),
                InlineKeyboardButton(
                    text=t.BTN_SUPPORT, url=f"https://t.me/{settings.support_username}"
                ),
            ],
            [InlineKeyboardButton(text=t.BTN_ABOUT, callback_data="about")],
        ]
    )


def back_to_home_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t.BTN_BACK, callback_data="home")]]
    )


def membership_gate_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_JOIN_CHANNEL, url=settings.channel_link)],
            [InlineKeyboardButton(text=t.BTN_CHECK_MEMBERSHIP, callback_data="check_membership")],
        ]
    )


def device_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t.DEVICE_ANDROID, callback_data="device:Android"),
                InlineKeyboardButton(text=t.DEVICE_IPHONE, callback_data="device:iPhone"),
            ],
            [
                InlineKeyboardButton(text=t.DEVICE_WINDOWS, callback_data="device:Windows"),
                InlineKeyboardButton(text=t.DEVICE_MAC, callback_data="device:Mac"),
            ],
            [InlineKeyboardButton(text=t.DEVICE_LINUX, callback_data="device:Linux")],
        ]
    )


def app_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t.APP_V2RAYNG, callback_data="app:v2rayNG"),
                InlineKeyboardButton(text=t.APP_NEKOBOX, callback_data="app:Nekobox"),
            ],
            [
                InlineKeyboardButton(text=t.APP_HIDDIFY, callback_data="app:Hiddify"),
                InlineKeyboardButton(text=t.APP_STREISAND, callback_data="app:Streisand"),
            ],
            [
                InlineKeyboardButton(text=t.APP_SHADOWROCKET, callback_data="app:Shadowrocket"),
                InlineKeyboardButton(text=t.APP_OTHER, callback_data="app:Other"),
            ],
        ]
    )
