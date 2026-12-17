"""Notification helpers for sending tickets, replies, ratings, and Mini App inquiries."""

from __future__ import annotations

import html
import logging
from typing import Any

from aiogram import Bot
from aiogram.types import InputMediaPhoto, InputMediaVideo

from bot.config import Config
from bot.i18n import category_label, service_type_label, status_label, t
from bot.keyboards import (
    admin_ticket_keyboard,
    rating_keyboard,
    user_ticket_actions_keyboard,
)

logger = logging.getLogger(__name__)


def format_price_uzs(price_uzs: int) -> str:
    """Format an integer UZS price with spaces (e.g. 320 000)."""
    return f"{price_uzs:,}".replace(",", " ")


def build_admin_ticket_text(ticket: dict[str, Any]) -> str:
    """Format a ticket summary message for administrators."""
    username = f"@{ticket['username']}" if ticket.get("username") else "—"
    lang_badge = "🇷🇺 RU" if ticket.get("user_language") == "ru" else "🇺🇿 UZ"
    cat_uz = category_label("uz", ticket["category"])
    stype_uz = service_type_label("uz", ticket.get("service_type", "visit"))
    status_uz = status_label("uz", ticket["status"])

    extra_lines: list[str] = []
    if ticket.get("latitude") is not None and ticket.get("longitude") is not None:
        lat = ticket["latitude"]
        lon = ticket["longitude"]
        extra_lines.append(
            f"🗺 Lokatsiya: <a href=\"https://maps.google.com/?q={lat},{lon}\">Google Maps</a> · "
            f"<a href=\"https://yandex.uz/maps/?pt={lon},{lat}&z=16&l=map\">Yandex Maps</a>"
        )
    if ticket.get("final_price_uzs"):
        extra_lines.append(
            f"💰 Yakuniy summa: <b>{format_price_uzs(int(ticket['final_price_uzs']))} so‘m</b>"
        )
    if ticket.get("rating"):
        stars = "⭐" * int(ticket["rating"])
        comment = f" — {html.escape(ticket['rating_comment'])}" if ticket.get("rating_comment") else ""
        extra_lines.append(f"🌟 Baho: {stars} ({ticket['rating']}/5){comment}")

    extra_block = ("\n" + "\n".join(extra_lines)) if extra_lines else ""

    return (
        f"🆕 <b>Ariza #{ticket['id']}</b> ({status_uz})\n"
        f"📂 Toifa: {html.escape(cat_uz)}\n"
        f"🚗 Format: {html.escape(stype_uz)}\n"
        f"👤 Mijoz: <b>{html.escape(ticket['full_name'])}</b> ({html.escape(username)}, {lang_badge})\n"
        f"📞 Telefon: <code>{html.escape(ticket['phone'])}</code>\n"
        f"📍 Manzil: {html.escape(ticket['address'])}"
        f"{extra_block}\n"
        f"🆔 User ID: <code>{ticket['user_id']}</code>\n\n"
        f"📝 <b>Muammo tavsifi:</b>\n{html.escape(ticket['description'])}"
    )


async def notify_admins_new_ticket(
    bot: Bot, config: Config, ticket: dict[str, Any]
) -> None:
    """Send a newly created ticket and any attached photos/videos/location to all admins."""
    text = build_admin_ticket_text(ticket)
    markup = admin_ticket_keyboard(ticket["id"], ticket["status"])
    photos: list[str] = ticket.get("photo_file_ids") or []
    videos: list[str] = ticket.get("video_file_ids") or []
    has_geo = ticket.get("latitude") is not None and ticket.get("longitude") is not None

    for admin_id in config.admin_ids:
        try:
            if len(photos) == 1 and not videos:
                await bot.send_photo(
                    chat_id=admin_id,
                    photo=photos[0],
                    caption=text[:1024],
                    reply_markup=markup,
                )
            elif len(videos) == 1 and not photos:
                await bot.send_video(
                    chat_id=admin_id,
                    video=videos[0],
                    caption=text[:1024],
                    reply_markup=markup,
                )
            elif photos or videos:
                media: list[InputMediaPhoto | InputMediaVideo] = [
                    InputMediaPhoto(media=fid) for fid in photos[:10]
                ]
                remaining = max(0, 10 - len(media))
                media.extend(InputMediaVideo(media=fid) for fid in videos[:remaining])
                if len(media) >= 2:
                    await bot.send_media_group(chat_id=admin_id, media=media)
                elif len(media) == 1:
                    if isinstance(media[0], InputMediaPhoto):
                        await bot.send_photo(chat_id=admin_id, photo=media[0].media)
                    else:
                        await bot.send_video(chat_id=admin_id, video=media[0].media)
                await bot.send_message(
                    chat_id=admin_id,
                    text=text,
                    reply_markup=markup,
                )
            else:
                await bot.send_message(
                    chat_id=admin_id,
                    text=text,
                    reply_markup=markup,
                )

            if has_geo:
                await bot.send_location(
                    chat_id=admin_id,
                    latitude=float(ticket["latitude"]),
                    longitude=float(ticket["longitude"]),
                )
        except Exception:
            logger.exception("Failed to notify admin %s about ticket #%s", admin_id, ticket["id"])


async def notify_admins_user_followup(
    bot: Bot,
    config: Config,
    ticket: dict[str, Any],
    text: str,
    photo_file_id: str | None = None,
    video_file_id: str | None = None,
) -> None:
    """Forward a user's follow-up message on an existing ticket to all admins."""
    header = (
        f"💬 <b>Mijozdan #{ticket['id']}-arizaga yangi xabar</b>\n"
        f"👤 {html.escape(ticket['full_name'])} (<code>{html.escape(ticket['phone'])}</code>)\n\n"
        f"{html.escape(text)}"
    )
    markup = admin_ticket_keyboard(ticket["id"], ticket["status"])
    for admin_id in config.admin_ids:
        try:
            if photo_file_id:
                await bot.send_photo(
                    chat_id=admin_id,
                    photo=photo_file_id,
                    caption=header[:1024],
                    reply_markup=markup,
                )
            elif video_file_id:
                await bot.send_video(
                    chat_id=admin_id,
                    video=video_file_id,
                    caption=header[:1024],
                    reply_markup=markup,
                )
            else:
                await bot.send_message(
                    chat_id=admin_id,
                    text=header,
                    reply_markup=markup,
                )
        except Exception:
            logger.exception("Failed to forward follow-up for ticket #%s to admin %s", ticket["id"], admin_id)


async def notify_user_admin_reply(
    bot: Bot,
    ticket: dict[str, Any],
    reply_text: str,
    photo_file_id: str | None = None,
    video_file_id: str | None = None,
) -> bool:
    """Deliver an admin's reply to the ticket owner in their chosen language."""
    lang = ticket.get("user_language") or "uz"
    formatted = t(
        lang,
        "admin_reply_received",
        ticket_id=ticket["id"],
        text=html.escape(reply_text) if reply_text else "📎",
    )
    markup = user_ticket_actions_keyboard(
        lang, ticket["id"], is_closed=(ticket["status"] == "closed")
    )
    try:
        if photo_file_id:
            await bot.send_photo(
                chat_id=ticket["user_id"],
                photo=photo_file_id,
                caption=formatted[:1024],
                reply_markup=markup,
            )
        elif video_file_id:
            await bot.send_video(
                chat_id=ticket["user_id"],
                video=video_file_id,
                caption=formatted[:1024],
                reply_markup=markup,
            )
        else:
            await bot.send_message(
                chat_id=ticket["user_id"],
                text=formatted,
                reply_markup=markup,
            )
        return True
    except Exception:
        logger.exception("Failed to deliver admin reply for ticket #%s", ticket["id"])
        return False


async def notify_user_status_change(
    bot: Bot,
    ticket: dict[str, Any],
    new_status: str,
) -> None:
    """Notify user when ticket status changes; ask for a star rating when closed."""
    lang = ticket.get("user_language") or "uz"
    try:
        await bot.send_message(
            chat_id=ticket["user_id"],
            text=t(
                lang,
                "ticket_status_updated_user",
                ticket_id=ticket["id"],
                status=status_label(lang, new_status),
            ),
        )
        if new_status == "closed" and not ticket.get("rating"):
            await bot.send_message(
                chat_id=ticket["user_id"],
                text=t(lang, "rating_prompt", ticket_id=ticket["id"]),
                reply_markup=rating_keyboard(ticket["id"]),
            )
    except Exception:
        logger.exception("Failed to notify user about status update for ticket #%s", ticket["id"])


async def notify_admins_rating(
    bot: Bot,
    config: Config,
    ticket: dict[str, Any],
    stars: int,
    comment: str = "",
) -> None:
    """Send customer's star rating and review to all admins."""
    star_icons = "⭐" * stars
    comment_block = f"\n💬 Izoh: {html.escape(comment)}" if comment else ""
    text = (
        f"🌟 <b>Mijoz bahosi — Ariza #{ticket['id']}</b>\n\n"
        f"👤 {html.escape(ticket['full_name'])}\n"
        f"📊 Baho: {star_icons} (<b>{stars}/5</b>)"
        f"{comment_block}"
    )
    for admin_id in config.admin_ids:
        try:
            await bot.send_message(chat_id=admin_id, text=text)
        except Exception:
            logger.exception("Failed to notify admin %s about rating", admin_id)


async def notify_admins_part_inquiry(
    bot: Bot,
    config: Config,
    tg_user: dict[str, Any],
    db_user: dict[str, Any] | None,
    items: list[dict[str, Any]],
    note: str,
    ticket_id: int | None = None,
) -> None:
    """Notify admins when a user submits a Mini App order, with inline ticket controls."""
    user_id = tg_user["id"]
    if db_user:
        name = db_user["full_name"]
        phone = db_user["phone"]
        address = db_user["address"]
        username = f"@{db_user['username']}" if db_user.get("username") else "—"
    else:
        first = tg_user.get("first_name", "")
        last = tg_user.get("last_name", "")
        name = f"{first} {last}".strip() or f"User {user_id}"
        phone = "Ro‘yxatdan o‘tmagan"
        address = "Ko‘rsatilmagan"
        username = f"@{tg_user['username']}" if tg_user.get("username") else "—"

    total_uzs = sum(item["part"]["price_uzs"] * item["qty"] for item in items)
    lines: list[str] = []
    for item in items:
        part = item["part"]
        qty = item["qty"]
        subtotal = format_price_uzs(part["price_uzs"] * qty)
        part_name = part.get("name_uz") or part.get("name_ru", "")
        qty_prefix = f"{qty}× " if qty > 1 else ""
        lines.append(f"• {qty_prefix}<b>{html.escape(part_name)}</b> — {subtotal} so‘m")

    items_block = "\n".join(lines)
    note_block = f"\n💬 Izoh: {html.escape(note)}" if note else ""
    ticket_header = f" (Ariza #{ticket_id})" if ticket_id else ""

    text = (
        f"🛒 <b>Mini App’dan buyurtma{ticket_header}</b>\n\n"
        f"{items_block}\n"
        f"💰 Jami: <b>{format_price_uzs(total_uzs)} so‘m</b>\n\n"
        f"👤 Mijoz: {html.escape(name)} ({html.escape(username)})\n"
        f"📞 Telefon: <code>{html.escape(phone)}</code>\n"
        f"📍 Manzil: {html.escape(address)}\n"
        f"🆔 User ID: <code>{user_id}</code>"
        f"{note_block}"
    )
    markup = admin_ticket_keyboard(ticket_id, "new") if ticket_id else None
    for admin_id in config.admin_ids:
        try:
            await bot.send_message(chat_id=admin_id, text=text, reply_markup=markup)
        except Exception:
            logger.exception("Failed to notify admin %s about Mini App inquiry", admin_id)
