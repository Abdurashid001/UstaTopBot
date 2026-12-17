"""User ticket creation (with location, photo, video), history, and rating handlers."""

from __future__ import annotations

import html

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.config import Config
from bot.database import Database
from bot.handlers.start import cmd_start
from bot.i18n import (
    TRANSLATIONS,
    category_label,
    normalize_lang,
    service_type_label,
    status_label,
    t,
)
from bot.keyboards import (
    cancel_keyboard,
    location_keyboard,
    main_menu_keyboard,
    photo_step_keyboard,
    rating_keyboard,
    service_type_keyboard,
    skip_comment_keyboard,
    ticket_categories_keyboard,
    user_ticket_actions_keyboard,
    user_tickets_keyboard,
)
from bot.notifications import (
    notify_admins_new_ticket,
    notify_admins_rating,
    notify_admins_user_followup,
)
from bot.states import CreateTicket, RateTicket, UserReplyTicket

router = Router(name="tickets")

REPORT_TEXTS = {TRANSLATIONS[lang]["btn_report_issue"] for lang in TRANSLATIONS}
MY_TICKETS_TEXTS = {TRANSLATIONS[lang]["btn_my_tickets"] for lang in TRANSLATIONS}
SKIP_PHOTO_TEXTS = {TRANSLATIONS[lang]["btn_skip_photo"] for lang in TRANSLATIONS}
SUBMIT_TICKET_TEXTS = {TRANSLATIONS[lang]["btn_submit_ticket"] for lang in TRANSLATIONS}
SKIP_LOC_TEXTS = {TRANSLATIONS[lang]["btn_skip_location"] for lang in TRANSLATIONS}
SKIP_COMMENT_TEXTS = {TRANSLATIONS[lang]["btn_skip_comment"] for lang in TRANSLATIONS}


@router.message(F.text.in_(REPORT_TEXTS))
@router.message(Command("report"))
async def start_ticket(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user:
        return
    user = await db.get_user(message.from_user.id)
    if not user:
        await cmd_start(message, state, db, config)
        return

    lang = normalize_lang(user["language"])
    await state.clear()
    await state.set_state(CreateTicket.choosing_category)
    await state.update_data(language=lang, photos=[], videos=[], latitude=None, longitude=None)
    await message.answer(
        t(lang, "ticket_choose_category"),
        reply_markup=ticket_categories_keyboard(lang),
    )


@router.callback_query(F.data == "ticket:cancel")
async def cb_ticket_cancel(
    callback: CallbackQuery, state: FSMContext, db: Database, config: Config
) -> None:
    await state.clear()
    if callback.from_user and callback.message:
        user = await db.get_user(callback.from_user.id)
        lang = normalize_lang(user["language"] if user else "uz")
        await callback.message.answer(
            t(lang, "action_cancelled"),
            reply_markup=main_menu_keyboard(lang, config) if user else None,
        )
    await callback.answer()


@router.callback_query(CreateTicket.choosing_category, F.data.startswith("tcat:"))
async def cb_ticket_category(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.data:
        return
    category = callback.data.split(":", 1)[1]
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))

    await state.update_data(category=category)
    await state.set_state(CreateTicket.choosing_service_type)
    if callback.message:
        await callback.message.answer(
            t(
                lang,
                "ticket_choose_service_type",
                category=category_label(lang, category),
            ),
            reply_markup=service_type_keyboard(lang),
        )
    await callback.answer()


@router.callback_query(CreateTicket.choosing_service_type, F.data.startswith("tstype:"))
async def cb_ticket_service_type(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.data:
        return
    service_type = callback.data.split(":", 1)[1]
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    category = data.get("category", "other")

    await state.update_data(service_type=service_type)
    if callback.message:
        if service_type == "visit":
            await state.set_state(CreateTicket.waiting_location)
            await callback.message.answer(
                t(lang, "ticket_ask_location"),
                reply_markup=location_keyboard(lang),
            )
        else:
            await state.set_state(CreateTicket.waiting_description)
            await callback.message.answer(
                t(
                    lang,
                    "ticket_ask_description",
                    category=category_label(lang, category),
                    service_type=service_type_label(lang, service_type),
                ),
                reply_markup=cancel_keyboard(lang),
            )
    await callback.answer()


@router.message(CreateTicket.waiting_location, F.location)
async def ticket_location_received(message: Message, state: FSMContext) -> None:
    if not message.location:
        return
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    category = data.get("category", "other")
    service_type = data.get("service_type", "visit")

    await state.update_data(
        latitude=message.location.latitude,
        longitude=message.location.longitude,
    )
    await state.set_state(CreateTicket.waiting_description)
    await message.answer(
        t(
            lang,
            "ticket_ask_description",
            category=category_label(lang, category),
            service_type=service_type_label(lang, service_type),
        ),
        reply_markup=cancel_keyboard(lang),
    )


@router.message(CreateTicket.waiting_location, F.text.in_(SKIP_LOC_TEXTS))
async def ticket_location_skipped(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    category = data.get("category", "other")
    service_type = data.get("service_type", "visit")

    await state.set_state(CreateTicket.waiting_description)
    await message.answer(
        t(
            lang,
            "ticket_ask_description",
            category=category_label(lang, category),
            service_type=service_type_label(lang, service_type),
        ),
        reply_markup=cancel_keyboard(lang),
    )


@router.message(CreateTicket.waiting_location)
async def ticket_location_fallback(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    await message.answer(
        t(lang, "ticket_ask_location"),
        reply_markup=location_keyboard(lang),
    )


@router.message(CreateTicket.waiting_description)
async def ticket_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    photos: list[str] = list(data.get("photos") or [])
    videos: list[str] = list(data.get("videos") or [])

    if message.photo:
        photos.append(message.photo[-1].file_id)
        description = (message.caption or "").strip()
    elif message.video:
        videos.append(message.video.file_id)
        description = (message.caption or "").strip()
    else:
        description = (message.text or "").strip()

    if len(description) < 5:
        await message.answer(t(lang, "ticket_invalid_description"))
        return

    await state.update_data(description=description, photos=photos, videos=videos)
    await state.set_state(CreateTicket.waiting_photos)
    await message.answer(
        t(lang, "ticket_ask_photo"),
        reply_markup=photo_step_keyboard(lang, has_media=bool(photos or videos)),
    )


@router.message(CreateTicket.waiting_photos, F.photo | F.video)
async def ticket_add_media(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    photos: list[str] = list(data.get("photos") or [])
    videos: list[str] = list(data.get("videos") or [])

    if message.photo:
        photos.append(message.photo[-1].file_id)
    elif message.video:
        videos.append(message.video.file_id)
    else:
        return

    prev_group = data.get("last_media_group_id")
    curr_group = message.media_group_id
    await state.update_data(photos=photos, videos=videos, last_media_group_id=curr_group)

    if curr_group and curr_group == prev_group:
        return

    await message.answer(
        t(lang, "ticket_photo_added", photo_count=len(photos), video_count=len(videos)),
        reply_markup=photo_step_keyboard(lang, has_media=True),
    )


@router.message(
    CreateTicket.waiting_photos,
    F.text.in_(SKIP_PHOTO_TEXTS | SUBMIT_TICKET_TEXTS),
)
async def ticket_submit(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user or not message.bot:
        return
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    category = data.get("category", "other")
    service_type = data.get("service_type", "visit")
    description = data.get("description", "")
    photos: list[str] = list(data.get("photos") or [])
    videos: list[str] = list(data.get("videos") or [])
    latitude = data.get("latitude")
    longitude = data.get("longitude")

    ticket = await db.create_ticket(
        user_id=message.from_user.id,
        category=category,
        service_type=service_type,
        description=description,
        photo_file_ids=photos,
        video_file_ids=videos,
        latitude=latitude,
        longitude=longitude,
    )
    await state.clear()

    await message.answer(
        t(
            lang,
            "ticket_submitted",
            ticket_id=ticket["id"],
            category=html.escape(category_label(lang, category)),
            service_type=html.escape(service_type_label(lang, service_type)),
            description=html.escape(description),
            photo_count=len(photos),
            video_count=len(videos),
        ),
        reply_markup=main_menu_keyboard(lang, config),
    )
    await notify_admins_new_ticket(message.bot, config, ticket)


@router.message(CreateTicket.waiting_photos)
async def ticket_waiting_photos_fallback(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    photos: list[str] = list(data.get("photos") or [])
    videos: list[str] = list(data.get("videos") or [])
    await message.answer(
        t(lang, "ticket_ask_photo"),
        reply_markup=photo_step_keyboard(lang, has_media=bool(photos or videos)),
    )


# ------------------------------------------------------------------
# My Tickets & Follow-ups
# ------------------------------------------------------------------
@router.message(F.text.in_(MY_TICKETS_TEXTS))
@router.message(Command("tickets"))
async def handle_my_tickets(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user:
        return
    user = await db.get_user(message.from_user.id)
    if not user:
        await cmd_start(message, state, db, config)
        return
    lang = normalize_lang(user["language"])
    tickets = await db.list_user_tickets(message.from_user.id)
    if not tickets:
        await message.answer(t(lang, "no_tickets"))
        return
    await message.answer(
        t(lang, "my_tickets_header"),
        reply_markup=user_tickets_keyboard(lang, tickets),
    )


@router.callback_query(F.data == "utickets:list")
async def cb_my_tickets_list(callback: CallbackQuery, db: Database) -> None:
    if not callback.from_user or not callback.message:
        return
    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    tickets = await db.list_user_tickets(callback.from_user.id)
    if not tickets:
        await callback.message.answer(t(lang, "no_tickets"))
    else:
        await callback.message.answer(
            t(lang, "my_tickets_header"),
            reply_markup=user_tickets_keyboard(lang, tickets),
        )
    await callback.answer()


@router.callback_query(F.data.startswith("uticket:"))
async def cb_user_ticket_detail(callback: CallbackQuery, db: Database) -> None:
    if not callback.from_user or not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket or ticket["user_id"] != callback.from_user.id:
        await callback.answer("Topilmadi / Не найдено", show_alert=True)
        return

    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    messages = await db.list_ticket_messages(ticket_id)

    messages_block = ""
    if messages:
        lines = [t(lang, "ticket_messages_title")]
        for msg in messages:
            sender = (
                t(lang, "msg_sender_admin")
                if msg["sender_role"] == "admin"
                else t(lang, "msg_sender_user")
            )
            body = html.escape(msg["text"]) if msg["text"] else "📎"
            lines.append(f"• <b>{sender}:</b> {body}")
        messages_block = "\n".join(lines)

    await callback.message.answer(
        t(
            lang,
            "ticket_detail",
            ticket_id=ticket["id"],
            category=html.escape(category_label(lang, ticket["category"])),
            service_type=html.escape(
                service_type_label(lang, ticket.get("service_type", "visit"))
            ),
            status=status_label(lang, ticket["status"]),
            created_at=ticket["created_at"],
            description=html.escape(ticket["description"]),
            messages_block=messages_block,
        ),
        reply_markup=user_ticket_actions_keyboard(
            lang, ticket["id"], is_closed=(ticket["status"] == "closed")
        ),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ureply:"))
async def cb_user_reply_start(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.from_user or not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket or ticket["user_id"] != callback.from_user.id:
        await callback.answer("Topilmadi / Не найдено", show_alert=True)
        return
    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    if ticket["status"] == "closed":
        await callback.answer(t(lang, "ticket_already_closed"), show_alert=True)
        return

    await state.set_state(UserReplyTicket.waiting_message)
    await state.update_data(reply_ticket_id=ticket_id, language=lang)
    await callback.message.answer(
        t(lang, "user_reply_prompt", ticket_id=ticket_id),
        reply_markup=cancel_keyboard(lang),
    )
    await callback.answer()


@router.message(UserReplyTicket.waiting_message)
async def user_reply_send(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user or not message.bot:
        return
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    ticket_id = int(data["reply_ticket_id"])

    photo_id = message.photo[-1].file_id if message.photo else None
    video_id = message.video.file_id if message.video else None
    text = (message.caption if (message.photo or message.video) else message.text) or ""
    text = text.strip()

    if not text and not photo_id and not video_id:
        await message.answer(t(lang, "user_reply_prompt", ticket_id=ticket_id))
        return

    await db.add_ticket_message(
        ticket_id=ticket_id,
        sender_role="user",
        sender_id=message.from_user.id,
        text=text,
        photo_file_id=photo_id,
    )
    await state.clear()
    ticket = await db.get_ticket(ticket_id)
    if ticket:
        await notify_admins_user_followup(
            message.bot,
            config,
            ticket,
            text or "📎",
            photo_file_id=photo_id,
            video_file_id=video_id,
        )

    await message.answer(
        t(lang, "user_reply_sent", ticket_id=ticket_id),
        reply_markup=main_menu_keyboard(lang, config),
    )


@router.callback_query(F.data.startswith("uclose:"))
async def cb_user_close_ticket(callback: CallbackQuery, db: Database) -> None:
    if not callback.from_user or not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket or ticket["user_id"] != callback.from_user.id:
        await callback.answer("Topilmadi / Не найдено", show_alert=True)
        return
    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    if ticket["status"] == "closed":
        await callback.answer(t(lang, "ticket_already_closed"), show_alert=True)
        return

    await db.update_ticket_status(ticket_id, "closed")
    await callback.message.answer(t(lang, "ticket_closed_user", ticket_id=ticket_id))
    if not ticket.get("rating"):
        await callback.message.answer(
            t(lang, "rating_prompt", ticket_id=ticket_id),
            reply_markup=rating_keyboard(ticket_id),
        )
    await callback.answer()


# ------------------------------------------------------------------
# Customer Rating Flow (1..5 stars + optional comment)
# ------------------------------------------------------------------
@router.callback_query(F.data.startswith("rate:"))
async def cb_rate_ticket(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.from_user or not callback.data or not callback.message:
        return
    _, tid_str, stars_str = callback.data.split(":", 2)
    ticket_id = int(tid_str)
    stars = max(1, min(5, int(stars_str)))

    ticket = await db.get_ticket(ticket_id)
    if not ticket or ticket["user_id"] != callback.from_user.id:
        await callback.answer("Topilmadi / Не найдено", show_alert=True)
        return

    user = await db.get_user(callback.from_user.id)
    lang = normalize_lang(user["language"] if user else "uz")
    await db.set_ticket_rating(ticket_id, stars)
    await state.set_state(RateTicket.waiting_comment)
    await state.update_data(rate_ticket_id=ticket_id, rate_stars=stars, language=lang)
    await callback.message.answer(
        t(lang, "rating_ask_comment", stars=stars),
        reply_markup=skip_comment_keyboard(lang),
    )
    await callback.answer("⭐")


@router.message(RateTicket.waiting_comment)
async def rate_ticket_comment(
    message: Message, state: FSMContext, db: Database, config: Config
) -> None:
    if not message.from_user or not message.bot:
        return
    data = await state.get_data()
    lang = normalize_lang(data.get("language"))
    ticket_id = int(data["rate_ticket_id"])
    stars = int(data["rate_stars"])

    raw_text = (message.text or "").strip()
    comment = "" if raw_text in SKIP_COMMENT_TEXTS else raw_text[:400]
    if comment:
        await db.set_ticket_rating(ticket_id, stars, comment=comment)

    await state.clear()
    ticket = await db.get_ticket(ticket_id)
    if ticket:
        await notify_admins_rating(message.bot, config, ticket, stars, comment=comment)

    await message.answer(
        t(lang, "rating_thanks", stars=stars),
        reply_markup=main_menu_keyboard(lang, config),
    )
