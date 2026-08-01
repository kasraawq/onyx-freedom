"""Admin panel handlers: /panel command and all its inline actions."""
from __future__ import annotations

import csv
import io

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.filters.admin import IsAdmin
from app.bot.keyboards.admin_kb import admin_panel_kb, cancel_kb
from app.bot.keyboards.user_kb import back_to_home_kb
from app.bot.states.admin_states import AdminStates
from app.bot.texts import messages as t
from app.services.broadcast_service import BroadcastService
from app.services.config_service import ConfigService
from app.services.user_service import UserService

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(Command("panel"))
async def cmd_panel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(t.ADMIN_PANEL_TITLE, reply_markup=admin_panel_kb())


@router.callback_query(F.data == "admin:cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(t.ADMIN_PANEL_TITLE, reply_markup=admin_panel_kb())
    await callback.answer(t.ADMIN_ACTION_CANCELLED)


@router.callback_query(F.data == "admin:back")
async def cb_back(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(t.ADMIN_PANEL_TITLE, reply_markup=admin_panel_kb())
    await callback.answer()


# ---------------------------------------------------------------------------
# Add config
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:add_config")
async def cb_add_config(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_new_config)
    await callback.message.edit_text(t.ASK_CONFIG_TEXT, reply_markup=cancel_kb())
    await callback.answer()


@router.message(AdminStates.waiting_new_config)
async def process_add_config(message: Message, state: FSMContext, session: AsyncSession) -> None:
    config_service = ConfigService(session)
    entry = await config_service.add_config(message.text or "")
    await state.clear()
    if entry is None:
        await message.answer(t.CONFIG_INVALID, reply_markup=admin_panel_kb())
        return
    await message.answer(t.CONFIG_ADDED.format(config_id=entry.id), reply_markup=admin_panel_kb())


# ---------------------------------------------------------------------------
# Remove config
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:remove_config")
async def cb_remove_config(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_config_id_remove)
    await callback.message.edit_text(t.ASK_CONFIG_ID_REMOVE, reply_markup=cancel_kb())
    await callback.answer()


@router.message(AdminStates.waiting_config_id_remove)
async def process_remove_config(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    config_id = _parse_int(message.text)
    if config_id is None:
        await message.answer(t.INVALID_ID_FORMAT, reply_markup=admin_panel_kb())
        return

    config_service = ConfigService(session)
    success = await config_service.delete_config(config_id)
    if not success:
        await message.answer(t.CONFIG_NOT_FOUND, reply_markup=admin_panel_kb())
        return
    await message.answer(t.CONFIG_REMOVED.format(config_id=config_id), reply_markup=admin_panel_kb())


# ---------------------------------------------------------------------------
# Activate / Deactivate config
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:activate")
async def cb_activate(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_config_id_activate)
    await callback.message.edit_text(t.ASK_CONFIG_ID_ACTIVATE, reply_markup=cancel_kb())
    await callback.answer()


@router.message(AdminStates.waiting_config_id_activate)
async def process_activate(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    config_id = _parse_int(message.text)
    if config_id is None:
        await message.answer(t.INVALID_ID_FORMAT, reply_markup=admin_panel_kb())
        return

    config_service = ConfigService(session)
    success = await config_service.set_active(config_id, True)
    if not success:
        await message.answer(t.CONFIG_NOT_FOUND, reply_markup=admin_panel_kb())
        return
    await message.answer(t.CONFIG_ACTIVATED.format(config_id=config_id), reply_markup=admin_panel_kb())


@router.callback_query(F.data == "admin:deactivate")
async def cb_deactivate(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_config_id_deactivate)
    await callback.message.edit_text(t.ASK_CONFIG_ID_DEACTIVATE, reply_markup=cancel_kb())
    await callback.answer()


@router.message(AdminStates.waiting_config_id_deactivate)
async def process_deactivate(message: Message, state: FSMContext, session: AsyncSession) -> None:
    await state.clear()
    config_id = _parse_int(message.text)
    if config_id is None:
        await message.answer(t.INVALID_ID_FORMAT, reply_markup=admin_panel_kb())
        return

    config_service = ConfigService(session)
    success = await config_service.set_active(config_id, False)
    if not success:
        await message.answer(t.CONFIG_NOT_FOUND, reply_markup=admin_panel_kb())
        return
    await message.answer(
        t.CONFIG_DEACTIVATED.format(config_id=config_id), reply_markup=admin_panel_kb()
    )


# ---------------------------------------------------------------------------
# List configs
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:list_configs")
async def cb_list_configs(callback: CallbackQuery, session: AsyncSession) -> None:
    config_service = ConfigService(session)
    configs = await config_service.list_configs(limit=50)
    if not configs:
        await callback.message.edit_text(t.CONFIG_LIST_EMPTY, reply_markup=admin_panel_kb())
        await callback.answer()
        return

    lines = [t.CONFIG_LIST_HEADER]
    for entry in configs:
        status = t.STATUS_ACTIVE if entry.active else t.STATUS_INACTIVE
        lines.append(t.CONFIG_LIST_ROW.format(id=entry.id, status=status, used=entry.used))

    text = "".join(lines)
    # Telegram message length limit safety
    if len(text) > 3800:
        text = text[:3800] + "\n\n… (لیست کوتاه شد)"
    await callback.message.edit_text(text, reply_markup=admin_panel_kb())
    await callback.answer()


# ---------------------------------------------------------------------------
# User count / stats
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:user_count")
async def cb_user_count(callback: CallbackQuery, session: AsyncSession) -> None:
    user_service = UserService(session)
    count = await user_service.count_all()
    await callback.message.edit_text(
        t.USER_COUNT_TEXT.format(count=count), reply_markup=admin_panel_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "admin:stats")
async def cb_stats(callback: CallbackQuery, session: AsyncSession) -> None:
    user_service = UserService(session)
    config_service = ConfigService(session)
    users_count = await user_service.count_all()
    config_stats = await config_service.stats()
    await callback.message.edit_text(
        t.STATS_TEXT.format(
            users=users_count,
            active_configs=config_stats["active"],
            total_configs=config_stats["total"],
            total_claims=config_stats["claims"],
        ),
        reply_markup=admin_panel_kb(),
    )
    await callback.answer()


# ---------------------------------------------------------------------------
# Broadcast
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:broadcast")
async def cb_broadcast(callback: CallbackQuery, state: FSMContext) -> None:
    await state.set_state(AdminStates.waiting_broadcast_message)
    await callback.message.edit_text(t.ASK_BROADCAST_TEXT, reply_markup=cancel_kb())
    await callback.answer()


@router.message(AdminStates.waiting_broadcast_message)
async def process_broadcast(
    message: Message, state: FSMContext, session: AsyncSession, bot: Bot
) -> None:
    await state.clear()
    await message.answer(t.BROADCAST_STARTED)

    broadcast_service = BroadcastService(session, bot)
    success, failure = await broadcast_service.broadcast_text(
        admin_telegram_id=message.from_user.id, text=message.text or ""
    )
    await message.answer(
        t.BROADCAST_FINISHED.format(success=success, failure=failure),
        reply_markup=admin_panel_kb(),
    )


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------
@router.callback_query(F.data == "admin:export_csv")
async def cb_export_csv(callback: CallbackQuery, session: AsyncSession) -> None:
    user_service = UserService(session)
    users = await user_service.list_all()
    if not users:
        await callback.answer(t.CSV_EXPORT_EMPTY, show_alert=True)
        return

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "telegram_id",
            "username",
            "first_name",
            "last_name",
            "display_name",
            "device",
            "client_app",
            "referral_code",
            "referral_count",
            "total_claims",
            "joined_at",
        ]
    )
    for user in users:
        writer.writerow(
            [
                user.telegram_id,
                user.username or "",
                user.first_name or "",
                user.last_name or "",
                user.display_name or "",
                user.device or "",
                user.client_app or "",
                user.referral_code,
                user.referral_count,
                user.total_claims,
                user.joined_at.isoformat(),
            ]
        )

    csv_bytes = buffer.getvalue().encode("utf-8-sig")
    document = BufferedInputFile(csv_bytes, filename="onyx_freedom_users.csv")
    await callback.message.answer_document(document, caption=t.CSV_EXPORT_CAPTION)
    await callback.answer()


def _parse_int(text: str | None) -> int | None:
    if not text:
        return None
    try:
        return int(text.strip())
    except ValueError:
        return None
