"""Router registration for UstaTop Zarafshon bot."""

from aiogram import Dispatcher

from bot.handlers.admin import router as admin_router
from bot.handlers.start import router as start_router
from bot.handlers.tickets import router as tickets_router


def register_routers(dp: Dispatcher) -> None:
    """Attach all feature routers to the main aiogram Dispatcher."""
    dp.include_router(start_router)
    dp.include_router(admin_router)
    dp.include_router(tickets_router)
