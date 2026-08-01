"""FSM states for the mandatory onboarding survey."""
from aiogram.fsm.state import State, StatesGroup


class SurveyStates(StatesGroup):
    waiting_name = State()
    waiting_device = State()
    waiting_app = State()
