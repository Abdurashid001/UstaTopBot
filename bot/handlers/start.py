"""Start, language selection, registration, profile, contacts, and Mini App entry handlers."""

from __future__ import annotations

import html
import re

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, MenuButtonWebApp, Message, WebAppInfo

from bot.config import Config
from bot.database import Database
from bot.i18n import TRANSLATIONS, normalize_lang, t
from bot.keyboards import (
    address_keyboard,
    cancel_keyboard,
    language_keyboard,
    main_menu_keyboard,
    miniapp_inline_keyboard,
    phone_keyboard,
    profile_keyboard,
)
from bot.notifications import format_price_uzs
from bot.states import Registration

router = Router(name="start")

CANCEL_TEXTS = {TRANSLATIONS[lang]["btn_cancel"] for lang in TRANSLATIONS}
PROFILE_TEXTS = {TRANSLATIONS[lang]["btn_profile"] for lang in TRANSLATIONS}
CONTACTS_TEXTS = {TRANSLATIONS[lang]["btn_contacts"] for lang in TRANSLATIONS}
LANG_TEXTS = {TRANSLATIONS[lang]["btn_change_lang"] for lang in TRANSLATIONS}
PARTS_TEXTS = {TRANSLATIONS[lang]["btn_spare_parts"] for lang in TRANSLATIONS}


def _clean_phone(raw: str) -> str | None:
    digits = re.sub(r"[^\d+]", "", raw.strip())
    just_digits = re.sub(r"\D", "", digits)
    if 7 <= len(just_digits) <= 15:
        return digits if digits.startswith("+") else f"+{just_digits}"
    return None


async def _sync_menu_button(message: Message, lang: str, config: Config) -> None:
    """Update the Telegram chat menu button to launch the Mini App if HTTPS is configured."""
    if not config.has_https_webapp or message.bot is None:
        return
    try:
        await message.bot.set_chat_menu_button(
            chat_id=message.chat.id,
            menu_button=MenuButtonWebApp(
                text=t(lang, "btn_spare_parts"),
                web_app=WebAppInfo(url=config.webapp_url_for_lang(lang)),
            ),
        )
    except Exception:
        pass


@router.message(Command("cancel"))
@router.message(F.text.in_(CANCEL_TEXTS))
async def handle_cancel(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    current_state = await state.get_state()
    user = await db.get_user(message.from_user.id) if message.from_user else None
    lang = user["language"] if user else (await state.get_data()).get("language", "uz")
    if current_state is None and not user:
        return
    await state.clear()
    if user:
        await message.answer(
            t(lang, "action_cancelled"),
            reply_markup=main_menu_keyboard(lang, config),
        )
    else:
        await message.answer(
            t(lang, "choose_language"),
            reply_markup=language_keyboard(),
        )
        await state.set_state(Registration.choosing_language)


@router.message(CommandStart())
async def cmd_start(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    if not message.from_user:
        return
    user = await db.get_user(message.from_user.id)
    if user:
        lang = normalize_lang(user["language"])
        await _sync_menu_button(message, lang, config)
        await message.answer(
            t(lang, "main_menu"),
            reply_markup=main_menu_keyboard(lang, config),
        )
        return

    await state.set_state(Registration.choosing_language)
    await message.answer(
        "👋 <b>UstaTop Zarafshon</b> botiga xush kelibsiz!\n"
        "Добро пожаловать в <b>UstaTop Zarafshon</b>!\n\n"
        "Tilni tanlang / Выберите язык:",
        reply_markup=language_keyboard(),
    )


@router.callback_query(F.data.startswith("lang:"))
async def cb_choose_language(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    if not callback.from_user or not callback.data:
        return
    lang = normalize_lang(callback.data.split(":", 1)[1])
    user = await db.get_user(callback.from_user.id)

    if user:
        await db.set_user_language(callback.from_user.id, lang)
        await state.clear()
        if callback.message:
            await _sync_menu_button(callback.message, lang, config)
            await callback.message.answer(
                t(lang, "language_updated"),
                reply_markup=main_menu_keyboard(lang, config),
            )
        await callback.answer()
        return

    await state.update_data(language=lang)
    await state.set_state(Registration.waiting_name)
    if callback.message:
        await callback.message.answer(
            t(lang, "reg_start"),
            reply_markup=cancel_keyboard(lang),
        )
    await callback.answer()


@router.message(Registration.waiting_name)
async def reg_name(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    name = (message.text or "").strip()
    if len(name) < 2 or name.startswith("/"):
        await message.answer(t(lang, "reg_invalid_name"))
        return

    await state.update_data(full_name=name)
    await state.set_state(Registration.waiting_phone)
    await message.answer(
        t(lang, "reg_ask_phone"),
        reply_markup=phone_keyboard(lang),
    )


@router.message(Registration.waiting_phone)
async def reg_phone(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))

    raw_phone = message.contact.phone_number if message.contact else (message.text or "")
    phone = _clean_phone(raw_phone)
    if not phone:
        await message.answer(
            t(lang, "reg_invalid_phone"),
            reply_markup=phone_keyboard(lang),
        )
        return

    await state.update_data(phone=phone)
    await state.set_state(Registration.waiting_address)
    await message.answer(
        t(lang, "reg_ask_address"),
        reply_markup=address_keyboard(lang),
    )


@router.message(Registration.waiting_address)
async def reg_address(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user:
        return
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    address = (message.text or "").strip()
    if len(address) < 2 or address.startswith("/"):
        await message.answer(
            t(lang, "reg_invalid_address"),
            reply_markup=address_keyboard(lang),
        )
        return

    user = await db.upsert_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        full_name=data["full_name"],
        phone=data["phone"],
        address=address,
        language=lang,
    )
    await state.clear()
    await _sync_menu_button(message, lang, config)
    await message.answer(
        t(
            lang,
            "reg_complete",
            full_name=html.escape(user["full_name"]),
            phone=html.escape(user["phone"]),
            address=html.escape(user["address"]),
        ),
        reply_markup=main_menu_keyboard(lang, config),
    )


@router.message(F.text.in_(LANG_TEXTS))
@router.message(Command("language"))
async def handle_change_language(message: Message) -> None:
    await message.answer(
        "🌐 Tilni tanlang / Выберите язык:",
        reply_markup=language_keyboard(),
    )


@router.message(F.text.in_(CONTACTS_TEXTS))
@router.message(Command("contacts"))
async def handle_contacts(message: Message, db: Database) -> None:
    user = await db.get_user(message.from_user.id) if message.from_user else None
    lang = normalize_lang(user["language"] if user else "uz")
    await message.answer(t(lang, "contacts_info"))


@router.message(F.text.in_(PROFILE_TEXTS))
@router.message(Command("profile"))
async def handle_profile(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user:
        return
    user = await db.get_user(message.from_user.id)
    if not user:
        await cmd_start(message, state, db, config)
        return
    lang = normalize_lang(user["language"])
    await message.answer(
        t(
            lang,
            "profile_view",
            full_name=html.escape(user["full_name"]),
            phone=html.escape(user["phone"]),
            address=html.escape(user["address"]),
        ),
        reply_markup=profile_keyboard(lang),
    )


@router.callback_query(F.data == "profile:edit")
async def cb_edit_profile(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.from_user:
        return
    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    await state.clear()
    await state.update_data(language=lang)
    await state.set_state(Registration.waiting_name)
    if callback.message:
        await callback.message.answer(
            t(lang, "reg_start"),
            reply_markup=cancel_keyboard(lang),
        )
    await callback.answer()


@router.message(F.text.in_(PARTS_TEXTS))
@router.message(Command("parts"))
async def handle_spare_parts(
    message: Message, db: Database, config: Config
) -> None:
    user = await db.get_user(message.from_user.id) if message.from_user else None
    lang = normalize_lang(user["language"] if user else "uz")

    inline = miniapp_inline_keyboard(lang, config)
    if inline is not None:
        await message.answer(t(lang, "miniapp_prompt"), reply_markup=inline)
        return

    parts = await db.list_spare_parts()
    if not parts:
        catalog_text = t(lang, "miniapp_catalog_empty")
    else:
        lines: list[str] = []
        for p in parts:
            name = p["name_ru"] if lang == "ru" else p["name_uz"]
            price = format_price_uzs(p["price_uzs"])
            currency = "сум" if lang == "ru" else "so‘m"
            stock_key = (
                "stock_in_stock"
                if p["stock_status"] == "in_stock"
                else ("stock_on_order" if p["stock_status"] == "on_order" else "stock_out")
            )
            lines.append(
                f"• <b>{html.escape(name)}</b>\n"
                f"  💰 {price} {currency} · {t(lang, stock_key)}"
            )
        catalog_text = "\n\n".join(lines)

    await message.answer(
        t(lang, "miniapp_not_https", catalog_text=catalog_text),
        reply_markup=main_menu_keyboard(lang, config) if user else None,
    )
