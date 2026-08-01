"""Handlers for the mandatory one-time onboarding questionnaire."""
from __future__ import annotations

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.keyboards.user_kb import app_kb, back_to_home_kb, device_kb, home_menu_kb
from app.bot.states.questionnaire import SurveyStates
from app.bot.texts import messages as t
from app.services.config_service import ConfigService
from app.services.user_service import UserService
from app.utils.validators import escape_html

router = Router(name="questionnaire")


@router.message(SurveyStates.waiting_name)
async def survey_name(message: Message, state: FSMContext) -> None:
    name = escape_html((message.text or "").strip())
    if not name:
        await message.answer(t.SURVEY_ASK_NAME)
        return
    await state.update_data(display_name=name)
    await state.set_state(SurveyStates.waiting_device)
    await message.answer(t.SURVEY_ASK_DEVICE, reply_markup=device_kb())


@router.callback_query(SurveyStates.waiting_device, F.data.startswith("device:"))
async def survey_device(callback: CallbackQuery, state: FSMContext) -> None:
    device = callback.data.split(":", maxsplit=1)[1]
    await state.update_data(device=device)
    await state.set_state(SurveyStates.waiting_app)
    await callback.message.edit_text(t.SURVEY_ASK_APP, reply_markup=app_kb())
    await callback.answer()


@router.callback_query(SurveyStates.waiting_app, F.data.startswith("app:"))
async def survey_app(callback: CallbackQuery, state: FSMContext, session: AsyncSession) -> None:
    client_app = callback.data.split(":", maxsplit=1)[1]
    data = await state.get_data()
    display_name = data.get("display_name", "کاربر")
    device = data.get("device", "نامشخص")

    user_service = UserService(session)
    await user_service.complete_survey(
        telegram_id=callback.from_user.id,
        display_name=display_name,
        device=device,
        client_app=client_app,
    )
    await state.clear()

    await callback.message.edit_text(t.SURVEY_DONE, reply_markup=home_menu_kb())
    await callback.answer()
