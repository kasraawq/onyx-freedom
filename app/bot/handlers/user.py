"""Handlers for regular user interactions: /start, home menu, config claims."""
from __future__ import annotations

from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.user_kb import (
    back_to_home_kb,
    device_kb,
    home_menu_kb,
    membership_gate_kb,
)
from app.bot.states.questionnaire import SurveyStates
from app.bot.texts import messages as t
from app.config import get_settings
from app.services.config_service import ConfigService
from app.services.membership_service import MembershipService
from app.services.referral_service import ReferralService
from app.services.user_service import UserService
from app.utils.logger import logger

router = Router(name="user")
settings = get_settings()


async def _show_home(target: Message | CallbackQuery) -> None:
    message = target.message if isinstance(target, CallbackQuery) else target
    await message.answer(t.HOME_MENU_TEXT, reply_markup=home_menu_kb())


@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession, state: FSMContext) -> None:
    await state.clear()
    user_service = UserService(session)

    referral_code = None
    if message.text and len(message.text.split()) > 1:
        payload = message.text.split(maxsplit=1)[1].strip()
        referral_code = payload or None

    user, created = await user_service.register(
        telegram_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
        language_code=message.from_user.language_code,
        referred_by_code=referral_code,
    )

    if created and user.referred_by:
        referral_service = ReferralService(session)
        bonus_owed = await referral_service.register_referral_and_check_bonus(user.referred_by)
        if bonus_owed:
            config_service = ConfigService(session)
            result = await config_service.deliver_config(user.referred_by, is_bonus=True)
            if result.success:
                await referral_service.mark_bonus_granted(user.referred_by)
                try:
                    await message.bot.send_message(
                        chat_id=user.referred_by,
                        text=t.BONUS_CONFIG_DELIVERED.format(config=result.config.config),
                    )
                except Exception as exc:  # noqa: BLE001
                    logger.warning(f"Could not notify referrer {user.referred_by}: {exc}")

    await message.answer(
        t.WELCOME.format(interval=settings.claim_interval_days),
        reply_markup=home_menu_kb(),
    )


@router.callback_query(F.data == "home")
async def cb_home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(t.HOME_MENU_TEXT, reply_markup=home_menu_kb())
    await callback.answer()


async def _is_member_or_prompt(callback: CallbackQuery, bot: Bot) -> bool:
    membership_service = MembershipService(bot)
    is_member = await membership_service.is_member(callback.from_user.id)
    if not is_member:
        await callback.message.edit_text(t.MUST_JOIN_CHANNEL, reply_markup=membership_gate_kb())
        await callback.answer()
    return is_member


@router.callback_query(F.data == "check_membership")
async def cb_check_membership(callback: CallbackQuery, bot: Bot) -> None:
    membership_service = MembershipService(bot)
    is_member = await membership_service.is_member(callback.from_user.id)
    if is_member:
        await callback.message.edit_text(t.MEMBERSHIP_CONFIRMED, reply_markup=back_to_home_kb())
    else:
        await callback.answer(t.NOT_MEMBER_YET, show_alert=True)


@router.callback_query(F.data == "get_config")
async def cb_get_config(
    callback: CallbackQuery, session: AsyncSession, bot: Bot, state: FSMContext
) -> None:
    if not await _is_member_or_prompt(callback, bot):
        return

    user_service = UserService(session)
    user = await user_service.get(callback.from_user.id)
    if user is None:
        await callback.answer(t.GENERIC_ERROR, show_alert=True)
        return

    if not user.survey_completed:
        await state.set_state(SurveyStates.waiting_name)
        await callback.message.edit_text(t.SURVEY_INTRO + "\n\n" + t.SURVEY_ASK_NAME)
        await callback.answer()
        return

    if not user_service.is_eligible(user, settings.claim_interval_days):
        remaining = user_service.time_remaining_text(user, settings.claim_interval_days)
        await callback.message.edit_text(
            t.WAIT_MESSAGE.format(remaining=remaining), reply_markup=back_to_home_kb()
        )
        await callback.answer()
        return

    config_service = ConfigService(session)
    result = await config_service.deliver_config(callback.from_user.id)
    if not result.success:
        await callback.message.edit_text(t.NO_ACTIVE_CONFIG, reply_markup=back_to_home_kb())
        await callback.answer()
        return

    await user_service.mark_claimed(callback.from_user.id)
    await callback.message.edit_text(
        t.CONFIG_DELIVERED.format(
            config=result.config.config, interval=settings.claim_interval_days
        ),
        reply_markup=back_to_home_kb(),
    )
    await callback.answer()


@router.callback_query(F.data == "time_left")
async def cb_time_left(callback: CallbackQuery, session: AsyncSession) -> None:
    user_service = UserService(session)
    user = await user_service.get(callback.from_user.id)
    if user is None or user.last_claim_at is None:
        await callback.answer("شما هنوز کانفیگی دریافت نکرده‌اید.", show_alert=True)
        return

    if user_service.is_eligible(user, settings.claim_interval_days):
        await callback.answer("✅ شما هم‌اکنون واجد شرایط دریافت کانفیگ هستید!", show_alert=True)
        return

    remaining = user_service.time_remaining_text(user, settings.claim_interval_days)
    await callback.message.edit_text(
        t.WAIT_MESSAGE.format(remaining=remaining), reply_markup=back_to_home_kb()
    )
    await callback.answer()


@router.callback_query(F.data == "about")
async def cb_about(callback: CallbackQuery, session: AsyncSession) -> None:
    from app.repositories.settings_repo import SettingsRepository
    from app.db.models.settings import SettingKeys

    settings_repo = SettingsRepository(session)
    about_text = await settings_repo.get(SettingKeys.ABOUT_TEXT, t.ABOUT_TEXT_DEFAULT)
    await callback.message.edit_text(about_text, reply_markup=back_to_home_kb())
    await callback.answer()


@router.callback_query(F.data == "invite_link")
async def cb_invite_link(callback: CallbackQuery, session: AsyncSession) -> None:
    user_service = UserService(session)
    user = await user_service.get(callback.from_user.id)
    if user is None:
        await callback.answer(t.GENERIC_ERROR, show_alert=True)
        return

    link = f"https://t.me/{settings.bot_username}?start={user.telegram_id}"
    await callback.message.edit_text(
        t.INVITE_TEXT.format(
            link=link, count=user.referral_count, needed=settings.referrals_for_bonus
        ),
        reply_markup=back_to_home_kb(),
    )
    await callback.answer()
