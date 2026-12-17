"""Admin panel, ticket reply, revenue tracking, broadcast, CSV export, and parts management."""

from __future__ import annotations

import csv
import html
import io

from aiogram import BaseMiddleware, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message, TelegramObject

from bot.config import Config
from bot.database import Database
from bot.i18n import status_label
from bot.keyboards import (
    admin_broadcast_confirm_keyboard,
    admin_menu_keyboard,
    admin_part_categories_keyboard,
    admin_part_detail_keyboard,
    admin_parts_keyboard,
    admin_ticket_keyboard,
    admin_tickets_list_keyboard,
)
from bot.notifications import (
    build_admin_ticket_text,
    format_price_uzs,
    notify_user_admin_reply,
    notify_user_status_change,
)
from bot.states import (
    AdminAddPart,
    AdminBroadcast,
    AdminEditPart,
    AdminReply,
    AdminSetTicketPrice,
)

router = Router(name="admin")


class AdminOnlyMiddleware(BaseMiddleware):
    """Ensure only configured ADMIN_IDS can trigger admin router handlers."""

    async def __call__(self, handler, event: TelegramObject, data: dict):
        config: Config | None = data.get("config")
        user = getattr(event, "from_user", None)
        if not config or not user or user.id not in config.admin_ids:
            if isinstance(event, CallbackQuery):
                await event.answer("⛔ Ruxsat yo‘q / Доступ запрещён", show_alert=True)
            elif isinstance(event, Message):
                await event.answer("⛔ Faqat adminlar uchun / Доступ только для администраторов.")
            return None
        return await handler(event, data)


router.message.middleware(AdminOnlyMiddleware())
router.callback_query.middleware(AdminOnlyMiddleware())


@router.message(Command("admin"))
async def cmd_admin(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "🛠 <b>Admin panel — UstaTop Zarafshon</b>",
        reply_markup=admin_menu_keyboard(),
    )


@router.callback_query(F.data == "adm:home")
async def cb_admin_home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    if callback.message:
        await callback.message.answer(
            "🛠 <b>Admin panel — UstaTop Zarafshon</b>",
            reply_markup=admin_menu_keyboard(),
        )
    await callback.answer()


@router.callback_query(F.data == "adm:stats")
async def cb_admin_stats(callback: CallbackQuery, db: Database) -> None:
    stats = await db.get_stats()
    rating_line = (
        f"⭐ O‘rtacha baho: <b>{stats['avg_rating']}/5</b> ({stats['rated_count']} ta baho)"
        if stats["rated_count"] > 0
        else "⭐ Baholar: hali yo‘q"
    )
    text = (
        "📊 <b>Statistika va Tushum — UstaTop Zarafshon</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{stats['users']}</b>\n"
        f"🎫 Jami arizalar: <b>{stats['tickets_total']}</b> "
        f"(🆕 Ochiq: <b>{stats['tickets_open']}</b> · ✅ Yopilgan: <b>{stats['tickets_closed']}</b>)\n"
        f"🧩 Katalog tovarlari: <b>{stats['parts']}</b>\n"
        f"{rating_line}\n\n"
        f"💰 <b>Tushum (kiritilgan summalar):</b>\n"
        f"• Bugun: <b>{format_price_uzs(stats['revenue_today_uzs'])} so‘m</b>\n"
        f"• Shu oy: <b>{format_price_uzs(stats['revenue_month_uzs'])} so‘m</b>\n"
        f"• Jami: <b>{format_price_uzs(stats['revenue_total_uzs'])} so‘m</b>"
    )
    if callback.message:
        await callback.message.answer(text, reply_markup=admin_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("adm:tickets:"))
async def cb_admin_tickets(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message:
        return
    scope = callback.data.split(":")[-1]
    statuses = ("new", "in_progress", "answered") if scope == "open" else None
    tickets = await db.list_tickets(statuses=statuses, limit=25)
    if not tickets:
        await callback.message.answer(
            "📭 Arizalar yo‘q / Заявок нет.",
            reply_markup=admin_menu_keyboard(),
        )
        await callback.answer()
        return

    title = "🆕 <b>Ochiq arizalar:</b>" if scope == "open" else "📋 <b>Oxirgi arizalar:</b>"
    await callback.message.answer(
        title,
        reply_markup=admin_tickets_list_keyboard(tickets),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_view:"))
async def cb_admin_view_ticket(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await callback.answer("Ariza topilmadi", show_alert=True)
        return

    text = build_admin_ticket_text(ticket)
    messages = await db.list_ticket_messages(ticket_id)
    if messages:
        hist = ["\n💬 <b>Yozishmalar:</b>"]
        for m in messages:
            who = "👨‍🔧 Admin" if m["sender_role"] == "admin" else "👤 Mijoz"
            body = html.escape(m["text"]) if m["text"] else "📎"
            hist.append(f"• <b>{who}:</b> {body}")
        text = f"{text}\n" + "\n".join(hist)

    photos = ticket.get("photo_file_ids") or []
    videos = ticket.get("video_file_ids") or []
    if callback.message.bot:
        if photos:
            await callback.message.bot.send_photo(
                chat_id=callback.message.chat.id, photo=photos[0]
            )
        if videos:
            await callback.message.bot.send_video(
                chat_id=callback.message.chat.id, video=videos[0]
            )

    await callback.message.answer(
        text,
        reply_markup=admin_ticket_keyboard(ticket["id"], ticket["status"]),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_reply:"))
async def cb_admin_reply_start(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await callback.answer("Ariza topilmadi", show_alert=True)
        return

    await state.set_state(AdminReply.waiting_reply)
    await state.update_data(ticket_id=ticket_id)
    await callback.message.answer(
        f"✍️ <b>#{ticket_id}</b>-ariza uchun javob yozing (matn, rasm yoki video):\n"
        f"Mijoz tili: <b>{ticket['user_language'].upper()}</b>\n\n"
        f"Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AdminReply.waiting_reply)
async def admin_reply_send(
    message: Message, state: FSMContext, db: Database
) -> None:
    if not message.from_user or not message.bot:
        return
    data = await state.get_data()
    ticket_id = int(data["ticket_id"])
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await state.clear()
        await message.answer("⚠️ Ariza topilmadi.")
        return

    photo_id = message.photo[-1].file_id if message.photo else None
    video_id = message.video.file_id if message.video else None
    text = (message.caption if (message.photo or message.video) else message.text) or ""
    text = text.strip()
    if not text and not photo_id and not video_id:
        await message.answer("⚠️ Javob uchun matn, rasm yoki video yuboring.")
        return

    await db.add_ticket_message(
        ticket_id=ticket_id,
        sender_role="admin",
        sender_id=message.from_user.id,
        text=text,
        photo_file_id=photo_id,
    )
    await state.clear()
    updated = await db.get_ticket(ticket_id)
    assert updated is not None
    delivered = await notify_user_admin_reply(
        message.bot, updated, text, photo_file_id=photo_id, video_file_id=video_id
    )
    status_note = "✅ Javob mijozga yuborildi." if delivered else "⚠️ Telegram orqali yetkazib bo‘lmadi (bot bloklangan bo‘lishi mumkin)."
    await message.answer(
        f"{status_note}\nAriza <b>#{ticket_id}</b> yangilandi.",
        reply_markup=admin_ticket_keyboard(ticket_id, updated["status"]),
    )


@router.message(Command("reply"))
async def cmd_quick_reply(message: Message, db: Database) -> None:
    """Shortcut: /reply <ticket_id> <response text>."""
    if not message.from_user or not message.bot or not message.text:
        return
    parts = message.text.split(maxsplit=2)
    if len(parts) < 3 or not parts[1].isdigit():
        await message.answer("Foydalanish: <code>/reply &lt;ticket_id&gt; &lt;javob matni&gt;</code>")
        return

    ticket_id = int(parts[1])
    reply_text = parts[2].strip()
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await message.answer(f"⚠️ Ariza #{ticket_id} topilmadi.")
        return

    await db.add_ticket_message(
        ticket_id=ticket_id,
        sender_role="admin",
        sender_id=message.from_user.id,
        text=reply_text,
    )
    updated = await db.get_ticket(ticket_id)
    assert updated is not None
    delivered = await notify_user_admin_reply(message.bot, updated, reply_text)
    if delivered:
        await message.answer(f"✅ <b>#{ticket_id}</b>-arizaga javob mijozga yuborildi.")
    else:
        await message.answer("⚠️ Javob saqlandi, lekin Telegram’ga yuborilmadi.")


@router.callback_query(F.data.startswith("adm_status:"))
async def cb_admin_status(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message or not callback.message.bot:
        return
    _, tid_str, new_status = callback.data.split(":", 2)
    ticket_id = int(tid_str)
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await callback.answer("Ariza topilmadi", show_alert=True)
        return

    await db.update_ticket_status(ticket_id, new_status)
    await notify_user_status_change(callback.message.bot, ticket, new_status)

    await callback.message.answer(
        f"📌 Ariza <b>#{ticket_id}</b> holati: {status_label('uz', new_status)}",
        reply_markup=admin_ticket_keyboard(ticket_id, new_status),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_tprice:"))
async def cb_admin_ticket_price_start(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.data or not callback.message:
        return
    ticket_id = int(callback.data.split(":", 1)[1])
    ticket = await db.get_ticket(ticket_id)
    if not ticket:
        await callback.answer("Ariza topilmadi", show_alert=True)
        return
    await state.set_state(AdminSetTicketPrice.waiting_price)
    await state.update_data(ticket_id=ticket_id)
    await callback.message.answer(
        f"💰 <b>#{ticket_id}</b>-ariza uchun yakuniy ta’mirlash narxini so‘mda kiriting "
        f"(masalan: <code>250000</code>):\nBekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AdminSetTicketPrice.waiting_price)
async def admin_ticket_price_save(
    message: Message, state: FSMContext, db: Database
) -> None:
    raw = (message.text or "").replace(" ", "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("⚠️ To‘g‘ri summa kiriting (masalan: 250000).")
        return

    data = await state.get_data()
    ticket_id = int(data["ticket_id"])
    price = int(raw)
    await db.set_ticket_final_price(ticket_id, price)
    await state.clear()
    ticket = await db.get_ticket(ticket_id)
    if ticket:
        await message.answer(
            f"✅ <b>#{ticket_id}</b>-ariza summasi saqlandi: <b>{format_price_uzs(price)} so‘m</b>",
            reply_markup=admin_ticket_keyboard(ticket_id, ticket["status"]),
        )


# ------------------------------------------------------------------
# Broadcast (/broadcast)
# ------------------------------------------------------------------
@router.message(Command("broadcast"))
@router.callback_query(F.data == "adm:broadcast")
async def start_broadcast(
    event: Message | CallbackQuery, state: FSMContext, db: Database
) -> None:
    users = await db.list_all_users()
    await state.set_state(AdminBroadcast.waiting_message)
    msg = (
        f"📢 <b>Ommaviy xabar yuborish (Broadcast)</b>\n"
        f"Qabul qiluvchilar soni: <b>{len(users)}</b> ta foydalanuvchi.\n\n"
        f"Yubormoqchi bo‘lgan matn yoki rasm+izohingizni yuboring (bekor qilish: /cancel):"
    )
    if isinstance(event, CallbackQuery):
        if event.message:
            await event.message.answer(msg)
        await event.answer()
    else:
        await event.answer(msg)


@router.message(AdminBroadcast.waiting_message)
async def broadcast_preview(
    message: Message, state: FSMContext, db: Database
) -> None:
    photo_id = message.photo[-1].file_id if message.photo else None
    text = (message.caption if message.photo else message.text) or ""
    text = text.strip()
    if not text and not photo_id:
        await message.answer("⚠️ Matn yoki rasm yuboring.")
        return

    users = await db.list_all_users()
    await state.update_data(bcast_text=text, bcast_photo=photo_id)
    await state.set_state(AdminBroadcast.confirming)
    await message.answer(
        f"📣 Ushbu xabar <b>{len(users)}</b> ta foydalanuvchiga yuborilsinmi?\n\n"
        f"{html.escape(text) if text else '🖼 [Rasm]'}",
        reply_markup=admin_broadcast_confirm_keyboard(),
    )


@router.callback_query(AdminBroadcast.confirming, F.data == "adm_bcast:send")
async def broadcast_execute(
    callback: CallbackQuery, state: FSMContext, db: Database
) -> None:
    if not callback.message or not callback.message.bot:
        return
    data = await state.get_data()
    text = data.get("bcast_text", "")
    photo_id = data.get("bcast_photo")
    await state.clear()

    users = await db.list_all_users()
    sent = 0
    failed = 0
    for u in users:
        try:
            if photo_id:
                await callback.message.bot.send_photo(
                    chat_id=u["user_id"],
                    photo=photo_id,
                    caption=text[:1024] if text else None,
                )
            else:
                await callback.message.bot.send_message(
                    chat_id=u["user_id"],
                    text=text,
                )
            sent += 1
        except Exception:
            failed += 1

    await callback.message.answer(
        f"✅ <b>Xabar yuborish yakunlandi!</b>\n"
        f"📨 Yetkazildi: <b>{sent}</b>\n"
        f"⚠️ Xatolik / bloklaganlar: <b>{failed}</b>",
        reply_markup=admin_menu_keyboard(),
    )
    await callback.answer()


# ------------------------------------------------------------------
# CSV Export (/export)
# ------------------------------------------------------------------
def build_tickets_csv(tickets: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "ID",
            "Status",
            "Category",
            "ServiceType",
            "Customer",
            "Phone",
            "Address",
            "Description",
            "FinalPriceUZS",
            "Rating",
            "RatingComment",
            "CreatedAt",
        ]
    )
    for t_row in tickets:
        writer.writerow(
            [
                t_row["id"],
                t_row["status"],
                t_row["category"],
                t_row.get("service_type", "visit"),
                t_row["full_name"],
                t_row["phone"],
                t_row["address"],
                t_row["description"],
                t_row.get("final_price_uzs") or "",
                t_row.get("rating") or "",
                t_row.get("rating_comment") or "",
                t_row["created_at"],
            ]
        )
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def build_parts_csv(parts: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "ID",
            "Category",
            "NameUZ",
            "NameRU",
            "PriceUZS",
            "StockStatus",
            "WarrantyMonths",
            "ImageURL",
        ]
    )
    for p in parts:
        writer.writerow(
            [
                p["id"],
                p["category"],
                p.get("name_uz", ""),
                p["name_ru"],
                p["price_uzs"],
                p["stock_status"],
                p["warranty_months"],
                p.get("image_url", ""),
            ]
        )
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


@router.message(Command("export"))
@router.callback_query(F.data == "adm:export")
async def export_csv(event: Message | CallbackQuery, db: Database) -> None:
    tickets = await db.list_tickets(limit=1000)
    parts = await db.list_spare_parts()

    t_doc = BufferedInputFile(build_tickets_csv(tickets), filename="ustatop_tickets.csv")
    p_doc = BufferedInputFile(build_parts_csv(parts), filename="ustatop_parts.csv")

    target = event.message if isinstance(event, CallbackQuery) else event
    if target:
        await target.answer_document(t_doc, caption=f"🎫 Arizalar ({len(tickets)} ta)")
        await target.answer_document(p_doc, caption=f"🧩 Ehtiyot qismlar ({len(parts)} ta)")
    if isinstance(event, CallbackQuery):
        await event.answer("📥 CSV tayyor")


# ------------------------------------------------------------------
# Spare Parts Management in Admin Panel
# ------------------------------------------------------------------
@router.callback_query(F.data == "adm:parts")
async def cb_admin_parts(callback: CallbackQuery, db: Database) -> None:
    if not callback.message:
        return
    parts = await db.list_spare_parts()
    await callback.message.answer(
        f"🧩 <b>Ehtiyot qismlar ({len(parts)} ta)</b>\n"
        "Narx yoki mavjudlikni o‘zgartirish uchun tanlang (yoki Mini App’da bevosita tahrirlang):",
        reply_markup=admin_parts_keyboard(parts),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_part:"))
async def cb_admin_part_detail(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message:
        return
    part_id = int(callback.data.split(":", 1)[1])
    part = await db.get_spare_part(part_id)
    if not part:
        await callback.answer("Topilmadi", show_alert=True)
        return

    price_str = format_price_uzs(part["price_uzs"])
    await callback.message.answer(
        f"🔩 <b>{html.escape(part['name_uz'])}</b>\n"
        f"🇷🇺 {html.escape(part['name_ru'])}\n\n"
        f"📂 Toifa: <code>{part['category']}</code>\n"
        f"💰 Narx: <b>{price_str} so‘m</b>\n"
        f"📦 Holat: <code>{part['stock_status']}</code>\n"
        f"🛡 Kafolat: {part['warranty_months']} oy\n\n"
        f"📝 {html.escape(part['description_uz'])}",
        reply_markup=admin_part_detail_keyboard(part_id, part["stock_status"]),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("adm_pstock:"))
async def cb_admin_part_stock(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message:
        return
    _, pid_str, stock = callback.data.split(":", 2)
    part_id = int(pid_str)
    await db.update_spare_part_stock(part_id, stock)
    await callback.message.edit_reply_markup(
        reply_markup=admin_part_detail_keyboard(part_id, stock)
    )
    await callback.answer("✅ Yangilandi")


@router.callback_query(F.data.startswith("adm_pprice:"))
async def cb_admin_part_price_start(
    callback: CallbackQuery, state: FSMContext
) -> None:
    if not callback.data or not callback.message:
        return
    part_id = int(callback.data.split(":", 1)[1])
    await state.set_state(AdminEditPart.waiting_new_price)
    await state.update_data(part_id=part_id)
    await callback.message.answer(
        "💰 Yangi narxni so‘mda kiriting (faqat raqam, masalan: <code>350000</code>):"
    )
    await callback.answer()


@router.message(AdminEditPart.waiting_new_price)
async def admin_part_price_save(
    message: Message, state: FSMContext, db: Database
) -> None:
    raw = (message.text or "").replace(" ", "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("⚠️ To‘g‘ri raqam kiriting (masalan: 350000).")
        return

    data = await state.get_data()
    part_id = int(data["part_id"])
    price = int(raw)
    await db.update_spare_part_price(part_id, price)
    await state.clear()
    part = await db.get_spare_part(part_id)
    if part:
        await message.answer(
            f"✅ <b>{html.escape(part['name_uz'])}</b> narxi yangilandi: "
            f"<b>{format_price_uzs(price)} so‘m</b>",
            reply_markup=admin_part_detail_keyboard(part_id, part["stock_status"]),
        )


@router.callback_query(F.data.startswith("adm_pdel:"))
async def cb_admin_part_delete(callback: CallbackQuery, db: Database) -> None:
    if not callback.data or not callback.message:
        return
    part_id = int(callback.data.split(":", 1)[1])
    await db.delete_spare_part(part_id)
    parts = await db.list_spare_parts()
    await callback.message.answer(
        "🗑 Tovar o‘chirildi.",
        reply_markup=admin_parts_keyboard(parts),
    )
    await callback.answer()


@router.callback_query(F.data == "adm:part_add")
async def cb_admin_part_add_start(
    callback: CallbackQuery, state: FSMContext
) -> None:
    await state.set_state(AdminAddPart.waiting_category)
    if callback.message:
        await callback.message.answer(
            "➕ <b>Yangi ehtiyot qism qo‘shish</b>\nToifani tanlang:",
            reply_markup=admin_part_categories_keyboard(),
        )
    await callback.answer()


@router.callback_query(AdminAddPart.waiting_category, F.data.startswith("adm_pcat:"))
async def cb_admin_part_add_cat(callback: CallbackQuery, state: FSMContext) -> None:
    if not callback.data or not callback.message:
        return
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(AdminAddPart.waiting_name_uz)
    await callback.message.answer("🇺🇿 Tovar nomini <b>o‘zbekcha</b> kiriting:")
    await callback.answer()


@router.message(AdminAddPart.waiting_name_uz)
async def admin_part_add_name_uz(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if len(text) < 2:
        await message.answer("⚠️ Kamida 2 ta belgi kiriting.")
        return
    await state.update_data(name_uz=text)
    await state.set_state(AdminAddPart.waiting_name_ru)
    await message.answer("🇷🇺 Введите название товара на <b>русском</b>:")


@router.message(AdminAddPart.waiting_name_ru)
async def admin_part_add_name_ru(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    if len(text) < 2:
        await message.answer("⚠️ Минимум 2 символа.")
        return
    await state.update_data(name_ru=text)
    await state.set_state(AdminAddPart.waiting_description_uz)
    await message.answer("🇺🇿 Qisqacha tavsif / mosligini <b>o‘zbekcha</b> kiriting:")


@router.message(AdminAddPart.waiting_description_uz)
async def admin_part_add_desc_uz(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    await state.update_data(description_uz=text)
    await state.set_state(AdminAddPart.waiting_description_ru)
    await message.answer("🇷🇺 Введите описание / совместимость на <b>русском</b>:")


@router.message(AdminAddPart.waiting_description_ru)
async def admin_part_add_desc_ru(message: Message, state: FSMContext) -> None:
    text = (message.text or "").strip()
    await state.update_data(description_ru=text)
    await state.set_state(AdminAddPart.waiting_price)
    await message.answer("💰 Narxini so‘mda kiriting (masalan: <code>450000</code>):")


@router.message(AdminAddPart.waiting_price)
async def admin_part_add_price(
    message: Message, state: FSMContext, db: Database
) -> None:
    raw = (message.text or "").replace(" ", "").strip()
    if not raw.isdigit() or int(raw) <= 0:
        await message.answer("⚠️ To‘g‘ri narx kiriting.")
        return

    data = await state.get_data()
    part = await db.add_spare_part(
        category=data["category"],
        name_ru=data["name_ru"],
        name_uz=data["name_uz"],
        description_ru=data["description_ru"],
        description_uz=data["description_uz"],
        price_uzs=int(raw),
    )
    await state.clear()
    await message.answer(
        f"✅ Tovar Mini App katalogiga qo‘shildi!\n\n"
        f"🔩 <b>{html.escape(part['name_uz'])}</b>\n"
        f"💰 {format_price_uzs(part['price_uzs'])} so‘m",
        reply_markup=admin_menu_keyboard(),
    )
