"""Reply and inline keyboard builders for UstaTop Zarafshon bot."""

from __future__ import annotations

from typing import Any

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    WebAppInfo,
)

from bot.config import Config
from bot.i18n import (
    TICKET_CATEGORY_KEYS,
    ZARAFSHON_DISTRICTS,
    category_label,
    normalize_lang,
    status_label,
    t,
)

PART_CATEGORIES = (
    ("storage", "💾 SSD / HDD"),
    ("ram", "🧠 RAM"),
    ("display", "🖥 Ekran / Матрица"),
    ("power", "🔋 Batareya / БП"),
    ("keyboard", "⌨️ Klaviatura"),
    ("cooling", "❄️ Kuler / Паста"),
    ("network", "📡 Router / Wi-Fi"),
    ("printer", "🖨 Printer / Картридж"),
    ("service", "🛠 Xizmat / Сервис"),
)


def language_keyboard() -> InlineKeyboardMarkup:
    """Language picker keyboard (Russian & Uzbek)."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
                InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
            ]
        ]
    )


def phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Keyboard with a Telegram contact share button and cancel option."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_share_phone"), request_contact=True)],
            [KeyboardButton(text=t(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def address_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Quick Zarafshon microdistrict selector keyboard."""
    resolved = normalize_lang(lang)
    districts = ZARAFSHON_DISTRICTS[resolved]
    rows: list[list[KeyboardButton]] = []
    for i in range(0, len(districts), 2):
        chunk = [KeyboardButton(text=d) for d in districts[i : i + 2]]
        rows.append(chunk)
    rows.append([KeyboardButton(text=t(resolved, "btn_cancel"))])
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True, one_time_keyboard=True)


def location_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Keyboard for sharing Telegram GPS location or skipping."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_share_location"), request_location=True)],
            [KeyboardButton(text=t(lang, "btn_skip_location"))],
            [KeyboardButton(text=t(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def cancel_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Single-button cancel reply keyboard."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "btn_cancel"))]],
        resize_keyboard=True,
    )


def skip_comment_keyboard(lang: str) -> ReplyKeyboardMarkup:
    """Keyboard for skipping optional rating review text."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t(lang, "btn_skip_comment"))]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def main_menu_keyboard(lang: str, config: Config) -> ReplyKeyboardMarkup:
    """Primary menu keyboard for registered users."""
    parts_button = (
        KeyboardButton(
            text=t(lang, "btn_spare_parts"),
            web_app=WebAppInfo(url=config.webapp_url_for_lang(lang)),
        )
        if config.has_https_webapp
        else KeyboardButton(text=t(lang, "btn_spare_parts"))
    )

    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_report_issue")), parts_button],
            [KeyboardButton(text=t(lang, "btn_my_tickets")), KeyboardButton(text=t(lang, "btn_profile"))],
            [KeyboardButton(text=t(lang, "btn_contacts")), KeyboardButton(text=t(lang, "btn_change_lang"))],
        ],
        resize_keyboard=True,
    )


def miniapp_inline_keyboard(lang: str, config: Config) -> InlineKeyboardMarkup | None:
    """Inline button to launch the Mini App when an HTTPS URL is configured."""
    if not config.has_https_webapp:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_open_miniapp"),
                    web_app=WebAppInfo(url=config.webapp_url_for_lang(lang)),
                )
            ]
        ]
    )


def profile_keyboard(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "btn_edit_profile"), callback_data="profile:edit")]
        ]
    )


def ticket_categories_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Inline category buttons for creating an IT support ticket."""
    rows: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(TICKET_CATEGORY_KEYS), 2):
        row = [
            InlineKeyboardButton(
                text=category_label(lang, code),
                callback_data=f"tcat:{code}",
            )
            for code in TICKET_CATEGORY_KEYS[i : i + 2]
        ]
        rows.append(row)
    rows.append([InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="ticket:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def service_type_keyboard(lang: str) -> InlineKeyboardMarkup:
    """Inline selector for home visit vs drop-off service."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t(lang, "stype_visit"), callback_data="tstype:visit")],
            [InlineKeyboardButton(text=t(lang, "stype_dropoff"), callback_data="tstype:dropoff")],
            [InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="ticket:cancel")],
        ]
    )


def photo_step_keyboard(lang: str, has_media: bool = False) -> ReplyKeyboardMarkup:
    """Reply keyboard shown while waiting for optional issue photos/videos."""
    primary_label = t(lang, "btn_submit_ticket") if has_media else t(lang, "btn_skip_photo")
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=primary_label)],
            [KeyboardButton(text=t(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
    )


def rating_keyboard(ticket_id: int) -> InlineKeyboardMarkup:
    """Inline 1..5 star rating buttons sent when a ticket is closed."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=f"{s}⭐", callback_data=f"rate:{ticket_id}:{s}")
                for s in range(1, 6)
            ]
        ]
    )


def user_tickets_keyboard(lang: str, tickets: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    """Inline list of a user's tickets."""
    rows = []
    for ticket in tickets:
        badge = status_label(lang, ticket["status"])
        short_desc = ticket["description"].replace("\n", " ")[:28]
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"#{ticket['id']} · {badge} · {short_desc}",
                    callback_data=f"uticket:{ticket['id']}",
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)


def user_ticket_actions_keyboard(
    lang: str, ticket_id: int, is_closed: bool
) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    if not is_closed:
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_reply_ticket", ticket_id=ticket_id),
                    callback_data=f"ureply:{ticket_id}",
                )
            ]
        )
        rows.append(
            [
                InlineKeyboardButton(
                    text=t(lang, "btn_close_ticket_user"),
                    callback_data=f"uclose:{ticket_id}",
                )
            ]
        )
    rows.append(
        [InlineKeyboardButton(text=t(lang, "btn_my_tickets"), callback_data="utickets:list")]
    )
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ------------------------------------------------------------------
# Admin Keyboards
# ------------------------------------------------------------------
def admin_ticket_keyboard(ticket_id: int, status: str) -> InlineKeyboardMarkup:
    """Inline action buttons attached to admin ticket notifications."""
    buttons: list[list[InlineKeyboardButton]] = [
        [
            InlineKeyboardButton(
                text=f"💬 Javob berish / Ответить (#{ticket_id})",
                callback_data=f"adm_reply:{ticket_id}",
            )
        ]
    ]
    row2: list[InlineKeyboardButton] = []
    if status not in ("in_progress", "closed"):
        row2.append(
            InlineKeyboardButton(
                text="🔧 Jarayonda / В работе",
                callback_data=f"adm_status:{ticket_id}:in_progress",
            )
        )
    if status != "closed":
        row2.append(
            InlineKeyboardButton(
                text="✅ Yopish / Закрыть",
                callback_data=f"adm_status:{ticket_id}:closed",
            )
        )
    if row2:
        buttons.append(row2)
    buttons.append(
        [
            InlineKeyboardButton(
                text=f"💰 Summa kiritish / Сумма (#{ticket_id})",
                callback_data=f"adm_tprice:{ticket_id}",
            )
        ]
    )
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def admin_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🆕 Ochiq / Открытые", callback_data="adm:tickets:open"),
                InlineKeyboardButton(text="📋 Barchasi / Все", callback_data="adm:tickets:all"),
            ],
            [
                InlineKeyboardButton(text="🧩 Tovarlar / Запчасти", callback_data="adm:parts"),
                InlineKeyboardButton(text="➕ Tovar qo‘shish", callback_data="adm:part_add"),
            ],
            [
                InlineKeyboardButton(text="📢 E’lon / Рассылка", callback_data="adm:broadcast"),
                InlineKeyboardButton(text="📥 CSV Export", callback_data="adm:export"),
            ],
            [
                InlineKeyboardButton(text="📊 Statistika va Tushum", callback_data="adm:stats"),
            ],
        ]
    )


def admin_broadcast_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Yuborish / Отправить", callback_data="adm_bcast:send"),
                InlineKeyboardButton(text="❌ Bekor qilish", callback_data="adm:home"),
            ]
        ]
    )


def admin_tickets_list_keyboard(tickets: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for ticket in tickets:
        short = ticket["description"].replace("\n", " ")[:24]
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"#{ticket['id']} [{ticket['status']}] {ticket['full_name']} — {short}",
                    callback_data=f"adm_view:{ticket['id']}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="⬅️ Admin panel", callback_data="adm:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_part_categories_keyboard() -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for i in range(0, len(PART_CATEGORIES), 2):
        chunk = [
            InlineKeyboardButton(text=label, callback_data=f"adm_pcat:{code}")
            for code, label in PART_CATEGORIES[i : i + 2]
        ]
        rows.append(chunk)
    rows.append([InlineKeyboardButton(text="❌ Bekor qilish / Отмена", callback_data="adm:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_parts_keyboard(parts: list[dict[str, Any]]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for part in parts[:25]:
        price_str = f"{part['price_uzs']:,}".replace(",", " ")
        icon = "✅" if part["stock_status"] == "in_stock" else ("⏳" if part["stock_status"] == "on_order" else "❌")
        rows.append(
            [
                InlineKeyboardButton(
                    text=f"{icon} {part['name_uz'][:28]} — {price_str} so‘m",
                    callback_data=f"adm_part:{part['id']}",
                )
            ]
        )
    rows.append([InlineKeyboardButton(text="➕ Tovar qo‘shish", callback_data="adm:part_add")])
    rows.append([InlineKeyboardButton(text="⬅️ Admin panel", callback_data="adm:home")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_part_detail_keyboard(part_id: int, stock_status: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="💰 Narxni o‘zgartirish / Изменить цену", callback_data=f"adm_pprice:{part_id}"
                )
            ],
            [
                InlineKeyboardButton(
                    text="✅ Mavjud" if stock_status != "in_stock" else "• Mavjud •",
                    callback_data=f"adm_pstock:{part_id}:in_stock",
                ),
                InlineKeyboardButton(
                    text="⏳ Buyurtma" if stock_status != "on_order" else "• Buyurtma •",
                    callback_data=f"adm_pstock:{part_id}:on_order",
                ),
                InlineKeyboardButton(
                    text="❌ Tugagan" if stock_status != "out_of_stock" else "• Tugagan •",
                    callback_data=f"adm_pstock:{part_id}:out_of_stock",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🗑 O‘chirish / Удалить", callback_data=f"adm_pdel:{part_id}"
                ),
                InlineKeyboardButton(
                    text="⬅️ Orqaga / Назад", callback_data="adm:parts"
                ),
            ],
        ]
    )
