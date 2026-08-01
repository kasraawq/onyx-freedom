"""Inline keyboards shown in the admin panel."""
from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.bot.texts import messages as t


def admin_panel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t.BTN_ADD_CONFIG, callback_data="admin:add_config"),
                InlineKeyboardButton(text=t.BTN_REMOVE_CONFIG, callback_data="admin:remove_config"),
            ],
            [
                InlineKeyboardButton(text=t.BTN_LIST_CONFIGS, callback_data="admin:list_configs"),
            ],
            [
                InlineKeyboardButton(text=t.BTN_ACTIVATE, callback_data="admin:activate"),
                InlineKeyboardButton(text=t.BTN_DEACTIVATE, callback_data="admin:deactivate"),
            ],
            [
                InlineKeyboardButton(text=t.BTN_USER_COUNT, callback_data="admin:user_count"),
                InlineKeyboardButton(text=t.BTN_STATS, callback_data="admin:stats"),
            ],
            [
                InlineKeyboardButton(text=t.BTN_BROADCAST, callback_data="admin:broadcast"),
            ],
            [
                InlineKeyboardButton(text=t.BTN_EXPORT_CSV, callback_data="admin:export_csv"),
            ],
        ]
    )


def cancel_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=t.BTN_CANCEL, callback_data="admin:cancel")]]
    )
