"""FSM state definitions for UstaTop Zarafshon bot."""

from aiogram.fsm.state import State, StatesGroup


class Registration(StatesGroup):
    choosing_language = State()
    waiting_name = State()
    waiting_phone = State()
    waiting_address = State()


class CreateTicket(StatesGroup):
    choosing_category = State()
    choosing_service_type = State()
    waiting_location = State()
    waiting_description = State()
    waiting_photos = State()


class UserReplyTicket(StatesGroup):
    waiting_message = State()


class RateTicket(StatesGroup):
    waiting_comment = State()


class AdminReply(StatesGroup):
    waiting_reply = State()


class AdminSetTicketPrice(StatesGroup):
    waiting_price = State()


class AdminBroadcast(StatesGroup):
    waiting_message = State()
    confirming = State()


class AdminAddPart(StatesGroup):
    waiting_category = State()
    waiting_name_ru = State()
    waiting_name_uz = State()
    waiting_description_ru = State()
    waiting_description_uz = State()
    waiting_price = State()


class AdminEditPart(StatesGroup):
    waiting_new_price = State()
