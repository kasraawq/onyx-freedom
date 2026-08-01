"""FSM states used inside the admin panel flows."""
from aiogram.fsm.state import State, StatesGroup


class AdminStates(StatesGroup):
    waiting_new_config = State()
    waiting_config_id_remove = State()
    waiting_config_id_activate = State()
    waiting_config_id_deactivate = State()
    waiting_broadcast_message = State()
