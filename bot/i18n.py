"""Bilingual (Russian & Uzbek) localization for UstaTop Zarafshon."""

from __future__ import annotations

from typing import Any

SUPPORTED_LANGUAGES = ("ru", "uz")
DEFAULT_LANGUAGE = "uz"

TRANSLATIONS: dict[str, dict[str, str]] = {
    "ru": {
        # Language selection & registration
        "choose_language": (
            "👋 Добро пожаловать в <b>UstaTop Zarafshon</b> — сервис ремонта и IT-поддержки в городе Зарафшан!\n\n"
            "Пожалуйста, выберите язык интерфейса:"
        ),
        "language_updated": "✅ Язык изменён на <b>Русский</b>.",
        "reg_start": (
            "📝 Для оформления заявок в городе Зарафшан пройдите быструю регистрацию.\n\n"
            "<b>Шаг 1/3.</b> Введите ваше <b>имя и фамилию</b>:"
        ),
        "reg_invalid_name": "⚠️ Пожалуйста, введите корректное имя (минимум 2 символа).",
        "reg_ask_phone": (
            "📱 <b>Шаг 2/3.</b> Отправьте ваш <b>номер телефона</b>.\n"
            "Нажмите кнопку ниже или введите номер вручную (например, <code>+998901234567</code>):"
        ),
        "btn_share_phone": "📱 Отправить номер телефона",
        "reg_invalid_phone": (
            "⚠️ Неверный формат номера. Нажмите кнопку «Отправить номер телефона» "
            "или введите номер в формате <code>+998901234567</code>."
        ),
        "reg_ask_address": (
            "📍 <b>Шаг 3/3.</b> Укажите ваш <b>район / микрорайон в г. Зарафшан</b>.\n"
            "Выберите вариант ниже или напишите точный адрес (улица, дом, квартира):"
        ),
        "reg_invalid_address": "⚠️ Пожалуйста, укажите ваш адрес или микрорайон (минимум 2 символа).",
        "reg_complete": (
            "🎉 <b>Регистрация завершена!</b>\n\n"
            "👤 Имя: {full_name}\n"
            "📞 Телефон: <code>{phone}</code>\n"
            "📍 Адрес (Зарафшан): {address}\n\n"
            "Теперь вы можете оставить заявку на ремонт или посмотреть цены на запчасти в Mini App."
        ),
        # Main menu
        "main_menu": (
            "🏠 <b>Главное меню — UstaTop Zarafshon</b>\n\n"
            "Выберите нужное действие:"
        ),
        "btn_report_issue": "🛠 Сообщить о проблеме",
        "btn_spare_parts": "🧩 Запчасти и цены",
        "btn_my_tickets": "📋 Мои заявки",
        "btn_profile": "👤 Профиль",
        "btn_contacts": "📍 Адрес и контакты",
        "btn_change_lang": "🌐 Язык (RU/UZ)",
        "btn_cancel": "❌ Отмена",
        "action_cancelled": "❌ Действие отменено. Вы вернулись в главное меню.",
        # Contacts / Info
        "contacts_info": (
            "📍 <b>Сервисный центр UstaTop — г. Зарафшан</b>\n\n"
            "🕒 Режим работы: Ежедневно, 09:00 – 20:00\n"
            "🚗 Выезд мастера по всему Зарафшану (1–14 мкр, Янги Зарафшон)\n"
            "🔧 Ремонт ноутбуков, ПК, принтеров, установка Windows и настройка Wi-Fi\n\n"
            "💡 Для вызова мастера или консультации нажмите <b>«🛠 Сообщить о проблеме»</b>."
        ),
        # Profile
        "profile_view": (
            "👤 <b>Ваш профиль</b>\n\n"
            "Имя: <b>{full_name}</b>\n"
            "Телефон: <code>{phone}</code>\n"
            "Адрес (Зарафшан): {address}\n"
            "Язык: 🇷🇺 Русский"
        ),
        "btn_edit_profile": "✏️ Обновить данные",
        # Ticket creation
        "ticket_choose_category": (
            "🛠 <b>Новая заявка в IT-сервис (Зарафшан)</b>\n\n"
            "Выберите категорию проблемы:"
        ),
        "cat_pc": "💻 Компьютер / Ноутбук",
        "cat_printer": "🖨 Принтер / Оргтехника",
        "cat_network": "🌐 Сеть / Wi-Fi / Роутер",
        "cat_software": "⚙️ Программы / Windows / OS",
        "cat_mobile": "📱 Телефон / Планшет",
        "cat_parts": "🧩 Заказ запчастей (Mini App)",
        "cat_other": "🔧 Другое",
        "ticket_choose_service_type": (
            "📂 Категория: <b>{category}</b>\n\n"
            "Как вам удобнее обслуживаться?"
        ),
        "stype_visit": "🚗 Выезд мастера на дом (Зарафшан)",
        "stype_dropoff": "🏪 Принесу устройство сам / Удалённо",
        "ticket_ask_location": (
            "📍 Отправьте вашу <b>геолокацию в Зарафшане</b>, чтобы мастер быстрее нашёл адрес (или пропустите этот шаг):"
        ),
        "btn_share_location": "📍 Отправить геолокацию",
        "btn_skip_location": "⏭ Пропустить локацию",
        "ticket_ask_description": (
            "📝 Категория: <b>{category}</b> · {service_type}\n\n"
            "Опишите проблему как можно подробнее (модель устройства, что именно не работает).\n"
            "💡 Вы также можете сразу отправить <b>фото или видео с подписью</b>."
        ),
        "ticket_invalid_description": "⚠️ Пожалуйста, опишите проблему текстом (минимум 5 символов).",
        "ticket_ask_photo": (
            "📸 Прикрепите <b>фото или короткое видео проблемы</b> (можно несколько файлов по одному).\n\n"
            "Когда закончите, нажмите <b>«Отправить заявку»</b> или <b>«Без фото/видео»</b>:"
        ),
        "ticket_photo_added": (
            "📎 Файл добавлен (фото: {photo_count}, видео: {video_count}). "
            "Можете отправить ещё или нажать <b>«✅ Отправить заявку»</b>."
        ),
        "btn_skip_photo": "⏭ Без фото/видео (отправить)",
        "btn_submit_ticket": "✅ Отправить заявку",
        "ticket_submitted": (
            "✅ <b>Заявка #{ticket_id} принята!</b>\n\n"
            "📂 Категория: {category}\n"
            "🚗 Формат: {service_type}\n"
            "📝 Описание: {description}\n"
            "📎 Медиа: фото {photo_count}, видео {video_count}\n"
            "📌 Статус: 🆕 Новая\n\n"
            "Мастер из Зарафшана скоро ответит вам прямо здесь."
        ),
        # My tickets & conversation
        "no_tickets": "📭 У вас пока нет созданных заявок.",
        "my_tickets_header": "📋 <b>Ваши заявки:</b> (нажмите на заявку для просмотра)",
        "ticket_detail": (
            "🎫 <b>Заявка #{ticket_id}</b>\n"
            "📂 Категория: {category}\n"
            "🚗 Формат: {service_type}\n"
            "📌 Статус: {status}\n"
            "🕒 Создана: {created_at}\n\n"
            "📝 <b>Описание:</b>\n{description}\n"
            "{messages_block}"
        ),
        "ticket_messages_title": "\n💬 <b>Переписка:</b>\n",
        "msg_sender_admin": "👨‍🔧 Мастер",
        "msg_sender_user": "👤 Вы",
        "btn_reply_ticket": "💬 Написать по заявке #{ticket_id}",
        "btn_close_ticket_user": "✅ Проблема решена",
        "user_reply_prompt": "✍️ Напишите сообщение или отправьте фото для заявки <b>#{ticket_id}</b>:",
        "user_reply_sent": "✅ Сообщение по заявке <b>#{ticket_id}</b> отправлено мастеру.",
        "ticket_closed_user": "✅ Заявка <b>#{ticket_id}</b> отмечена как закрытая. Спасибо за обращение в UstaTop!",
        "ticket_already_closed": "ℹ️ Эта заявка уже закрыта.",
        # Status labels
        "status_new": "🆕 Новая",
        "status_in_progress": "🔧 В работе",
        "status_answered": "💬 Есть ответ",
        "status_closed": "✅ Закрыта",
        # User receives admin reply & rating
        "admin_reply_received": (
            "👨‍🔧 <b>Ответ мастера по заявке #{ticket_id}:</b>\n\n"
            "{text}"
        ),
        "ticket_status_updated_user": "📌 Статус вашей заявки <b>#{ticket_id}</b> обновлён: {status}",
        "rating_prompt": (
            "⭐ Пожалуйста, оцените работу мастера по заявке <b>#{ticket_id}</b>:"
        ),
        "rating_ask_comment": (
            "Спасибо за оценку <b>{stars}⭐</b>! Вы можете написать короткий отзыв или пропустить:"
        ),
        "btn_skip_comment": "⏭ Пропустить отзыв",
        "rating_thanks": "🙏 Спасибо! Ваша оценка ({stars}⭐) сохранена.",
        # Mini App
        "miniapp_prompt": (
            "🧩 <b>Каталог запчастей и цен — UstaTop Zarafshon</b>\n\n"
            "Нажмите кнопку ниже, чтобы открыть интерактивный прайс-лист (Mini App):"
        ),
        "btn_open_miniapp": "🚀 Открыть каталог запчастей",
        "miniapp_not_https": (
            "🧩 <b>Каталог запчастей — UstaTop Zarafshon</b>\n\n"
            "⚠️ Для кнопки Mini App требуется HTTPS-ссылка (<code>WEBAPP_URL</code> в <code>.env</code>).\n"
            "Пока показываем актуальный список из базы:\n\n"
            "{catalog_text}"
        ),
        "miniapp_catalog_empty": "Каталог пока пуст.",
        "miniapp_order_ticket_created": (
            "🛒 <b>Заказ из Mini App оформлен как заявка #{ticket_id}!</b>\n\n"
            "{summary}\n\n"
            "Отслеживайте статус в разделе <b>«📋 Мои заявки»</b>."
        ),
        "stock_in_stock": "✅ В наличии",
        "stock_on_order": "⏳ Под заказ",
        "stock_out": "❌ Нет в наличии",
    },
    "uz": {
        # Language selection & registration
        "choose_language": (
            "👋 <b>UstaTop Zarafshon</b> — Zarafshon shahridagi IT ta’mirlash va texnik yordam xizmatiga xush kelibsiz!\n\n"
            "Iltimos, interfeys tilini tanlang:"
        ),
        "language_updated": "✅ Interfeys tili <b>O‘zbekcha</b>ga o‘zgartirildi.",
        "reg_start": (
            "📝 Zarafshon shahrida ariza qoldirish uchun qisqa ro‘yxatdan o‘ting.\n\n"
            "<b>1/3-qadam.</b> <b>Ism va familiyangizni</b> kiriting:"
        ),
        "reg_invalid_name": "⚠️ Iltimos, to‘g‘ri ism kiriting (kamida 2 ta belgi).",
        "reg_ask_phone": (
            "📱 <b>2/3-qadam.</b> <b>Telefon raqamingizni</b> yuboring.\n"
            "Pastdagi tugmani bosing yoki raqamni qo‘lda kiriting (masalan: <code>+998901234567</code>):"
        ),
        "btn_share_phone": "📱 Telefon raqamni yuborish",
        "reg_invalid_phone": (
            "⚠️ Telefon raqami noto‘g‘ri. «Telefon raqamni yuborish» tugmasini bosing "
            "yoki <code>+998901234567</code> shaklida kiriting."
        ),
        "reg_ask_address": (
            "📍 <b>3/3-qadam.</b> <b>Zarafshon shahridagi manzilingizni</b> tanlang.\n"
            "Pastdagi mikrorayonlardan birini tanlang yoki aniq manzilni yozing (ko‘cha, uy, xonadon):"
        ),
        "reg_invalid_address": "⚠️ Iltimos, manzil yoki mikrorayonni kiriting (kamida 2 ta belgi).",
        "reg_complete": (
            "🎉 <b>Ro‘yxatdan o‘tish yakunlandi!</b>\n\n"
            "👤 Ism: {full_name}\n"
            "📞 Telefon: <code>{phone}</code>\n"
            "📍 Manzil (Zarafshon): {address}\n\n"
            "Endi IT muammo bo‘yicha ariza yuborishingiz yoki Mini App orqali ehtiyot qismlar narxini ko‘rishingiz mumkin."
        ),
        # Main menu
        "main_menu": (
            "🏠 <b>Asosiy menyu — UstaTop Zarafshon</b>\n\n"
            "Kerakli bo‘limni tanlang:"
        ),
        "btn_report_issue": "🛠 Muammo haqida yozish",
        "btn_spare_parts": "🧩 Ehtiyot qismlar va narxlar",
        "btn_my_tickets": "📋 Mening arizalarim",
        "btn_profile": "👤 Profil",
        "btn_contacts": "📍 Manzil va aloqa",
        "btn_change_lang": "🌐 Til (RU/UZ)",
        "btn_cancel": "❌ Bekor qilish",
        "action_cancelled": "❌ Amal bekor qilindi. Asosiy menyuga qaytdingiz.",
        # Contacts / Info
        "contacts_info": (
            "📍 <b>UstaTop servis markazi — Zarafshon shahri</b>\n\n"
            "🕒 Ish vaqti: Har kuni, 09:00 – 20:00\n"
            "🚗 Zarafshon bo‘ylab ustaning uyga borishi (1–14 mkr, Yangi Zarafshon)\n"
            "🔧 Noutbuk, kompyuter, printer ta’miri, Windows o‘rnatish va Wi-Fi sozlash\n\n"
            "💡 Usta chaqirish yoki maslahat olish uchun <b>«🛠 Muammo haqida yozish»</b> tugmasini bosing."
        ),
        # Profile
        "profile_view": (
            "👤 <b>Sizning profilingiz</b>\n\n"
            "Ism: <b>{full_name}</b>\n"
            "Telefon: <code>{phone}</code>\n"
            "Manzil (Zarafshon): {address}\n"
            "Til: 🇺🇿 O‘zbekcha"
        ),
        "btn_edit_profile": "✏️ Ma’lumotlarni yangilash",
        # Ticket creation
        "ticket_choose_category": (
            "🛠 <b>IT-servisga yangi ariza (Zarafshon)</b>\n\n"
            "Muammo turini tanlang:"
        ),
        "cat_pc": "💻 Kompyuter / Noutbuk",
        "cat_printer": "🖨 Printer / Orgtexnika",
        "cat_network": "🌐 Tarmoq / Wi-Fi / Router",
        "cat_software": "⚙️ Dasturlar / Windows / OS",
        "cat_mobile": "📱 Telefon / Planshet",
        "cat_parts": "🧩 Ehtiyot qism buyurtmasi (Mini App)",
        "cat_other": "🔧 Boshqa",
        "ticket_choose_service_type": (
            "📂 Toifa: <b>{category}</b>\n\n"
            "Xizmat ko‘rsatish usulini tanlang:"
        ),
        "stype_visit": "🚗 Usta uyga/ofisga borsin (Zarafshon)",
        "stype_dropoff": "🏪 O‘zim olib boraman / Masofaviy",
        "ticket_ask_location": (
            "📍 Usta tezroq topishi uchun <b>Zarafshondagi lokatsiyangizni</b> yuboring (yoki o‘tkazib yuboring):"
        ),
        "btn_share_location": "📍 Lokatsiyani yuborish",
        "btn_skip_location": "⏭ Lokatsiyani o‘tkazib yuborish",
        "ticket_ask_description": (
            "📝 Toifa: <b>{category}</b> · {service_type}\n\n"
            "Muammoni batafsil yozing (qurilma modeli, aynan nima ishlamayapti).\n"
            "💡 Xohlasangiz darhol <b>izohli rasm yoki video</b> ham yuborishingiz mumkin."
        ),
        "ticket_invalid_description": "⚠️ Iltimos, muammoni matn bilan batafsilroq yozing (kamida 5 ta belgi).",
        "ticket_ask_photo": (
            "📸 Muammoning <b>rasmini yoki qisqa videosini</b> biriktiring (bir nechta fayl yuborish mumkin).\n\n"
            "Tugatgach <b>«Arizani yuborish»</b> yoki <b>«Media faylsiz yuborish»</b> tugmasini bosing:"
        ),
        "ticket_photo_added": (
            "📎 Fayl qo‘shildi (rasm: {photo_count}, video: {video_count}). "
            "Yana yuborishingiz yoki <b>«✅ Arizani yuborish»</b> tugmasini bosishingiz mumkin."
        ),
        "btn_skip_photo": "⏭ Media faylsiz (yuborish)",
        "btn_submit_ticket": "✅ Arizani yuborish",
        "ticket_submitted": (
            "✅ <b>#{ticket_id}-raqamli ariza qabul qilindi!</b>\n\n"
            "📂 Toifa: {category}\n"
            "🚗 Xizmat turi: {service_type}\n"
            "📝 Tavsif: {description}\n"
            "📎 Media: rasm {photo_count} ta, video {video_count} ta\n"
            "📌 Holat: 🆕 Yangi\n\n"
            "Zarafshonlik usta tez orada shu yerning o‘zida javob beradi."
        ),
        # My tickets & conversation
        "no_tickets": "📭 Sizda hozircha yuborilgan arizalar yo‘q.",
        "my_tickets_header": "📋 <b>Sizning arizalaringiz:</b> (batafsil ko‘rish uchun ustiga bosing)",
        "ticket_detail": (
            "🎫 <b>#{ticket_id}-ariza</b>\n"
            "📂 Toifa: {category}\n"
            "🚗 Xizmat turi: {service_type}\n"
            "📌 Holat: {status}\n"
            "🕒 Yaratilgan: {created_at}\n\n"
            "📝 <b>Tavsif:</b>\n{description}\n"
            "{messages_block}"
        ),
        "ticket_messages_title": "\n💬 <b>Yozishmalar:</b>\n",
        "msg_sender_admin": "👨‍🔧 Usta",
        "msg_sender_user": "👤 Siz",
        "btn_reply_ticket": "💬 #{ticket_id}-arizaga yozish",
        "btn_close_ticket_user": "✅ Muammo hal bo‘ldi",
        "user_reply_prompt": "✍️ <b>#{ticket_id}</b>-ariza uchun xabar yozing yoki rasm yuboring:",
        "user_reply_sent": "✅ <b>#{ticket_id}</b>-ariza bo‘yicha xabaringiz ustaga yuborildi.",
        "ticket_closed_user": "✅ <b>#{ticket_id}</b>-ariza yopildi. UstaTop xizmatidan foydalanganingiz uchun rahmat!",
        "ticket_already_closed": "ℹ️ Bu ariza allaqachon yopilgan.",
        # Status labels
        "status_new": "🆕 Yangi",
        "status_in_progress": "🔧 Jarayonda",
        "status_answered": "💬 Javob berildi",
        "status_closed": "✅ Yopildi",
        # User receives admin reply & rating
        "admin_reply_received": (
            "👨‍🔧 <b>Ustaning #{ticket_id}-arizaga javobi:</b>\n\n"
            "{text}"
        ),
        "ticket_status_updated_user": "📌 Sizning <b>#{ticket_id}</b>-arizangiz holati yangilandi: {status}",
        "rating_prompt": (
            "⭐ Iltimos, <b>#{ticket_id}</b>-ariza bo‘yicha ustaning xizmatini baholang:"
        ),
        "rating_ask_comment": (
            "<b>{stars}⭐</b> baho uchun rahmat! Qisqa fikr yozishingiz yoki o‘tkazib yuborishingiz mumkin:"
        ),
        "btn_skip_comment": "⏭ Fikrsiz yakunlash",
        "rating_thanks": "🙏 Rahmat! Bahoyingiz ({stars}⭐) qabul qilindi.",
        # Mini App
        "miniapp_prompt": (
            "🧩 <b>Ehtiyot qismlar va narxlar katalogi — UstaTop Zarafshon</b>\n\n"
            "Zarafshon bo‘yicha dolzarb ehtiyot qismlar va xizmat narxlarini ko‘rish uchun pastdagi tugmani bosing:"
        ),
        "btn_open_miniapp": "🚀 Ehtiyot qismlar katalogini ochish",
        "miniapp_not_https": (
            "🧩 <b>Ehtiyot qismlar katalogi — UstaTop Zarafshon</b>\n\n"
            "⚠️ Telegram Mini App tugmasi ishlashi uchun HTTPS manzil (<code>WEBAPP_URL</code>) kerak.\n"
            "Hozircha bazadagi dolzarb narxlar ro‘yxati:\n\n"
            "{catalog_text}"
        ),
        "miniapp_catalog_empty": "Katalog hozircha bo‘sh.",
        "miniapp_order_ticket_created": (
            "🛒 <b>Mini App buyurtmangiz #{ticket_id}-ariza sifatida ro‘yxatga olindi!</b>\n\n"
            "{summary}\n\n"
            "Holatini <b>«📋 Mening arizalarim»</b> bo‘limida kuzatishingiz mumkin."
        ),
        "stock_in_stock": "✅ Mavjud",
        "stock_on_order": "⏳ Buyurtma asosida",
        "stock_out": "❌ Tugagan",
    },
}

ZARAFSHON_DISTRICTS: dict[str, tuple[str, ...]] = {
    "ru": (
        "1–4 мкр (Зарафшан)",
        "5–8 мкр (Зарафшан)",
        "9–12 мкр (Зарафшан)",
        "13–14 мкр (Зарафшан)",
        "Янги Зарафшон / Мурунтау",
        "Промзона / Другое",
    ),
    "uz": (
        "1–4 mkr (Zarafshon)",
        "5–8 mkr (Zarafshon)",
        "9–12 mkr (Zarafshon)",
        "13–14 mkr (Zarafshon)",
        "Yangi Zarafshon / Muruntau",
        "Sanoat zonasi / Boshqa",
    ),
}

TICKET_CATEGORY_KEYS = ("pc", "printer", "network", "software", "mobile", "other")


def normalize_lang(lang: str | None) -> str:
    """Return a valid supported language code."""
    if lang in SUPPORTED_LANGUAGES:
        return lang
    return DEFAULT_LANGUAGE


def t(lang: str | None, key: str, **kwargs: Any) -> str:
    """Translate a key into the specified language with optional format arguments."""
    resolved_lang = normalize_lang(lang)
    template = TRANSLATIONS[resolved_lang].get(key) or TRANSLATIONS[DEFAULT_LANGUAGE][key]
    if kwargs:
        return template.format(**kwargs)
    return template


def category_label(lang: str | None, category_code: str) -> str:
    """Return localized display label for a ticket category code."""
    key = f"cat_{category_code}"
    resolved_lang = normalize_lang(lang)
    if key in TRANSLATIONS[resolved_lang]:
        return t(resolved_lang, key)
    return category_code


def status_label(lang: str | None, status_code: str) -> str:
    """Return localized display label for a ticket status code."""
    key = f"status_{status_code}"
    resolved_lang = normalize_lang(lang)
    if key in TRANSLATIONS[resolved_lang]:
        return t(resolved_lang, key)
    return status_code


def service_type_label(lang: str | None, service_type: str) -> str:
    """Return localized display label for service delivery mode (visit/dropoff)."""
    key = f"stype_{service_type}"
    resolved_lang = normalize_lang(lang)
    if key in TRANSLATIONS[resolved_lang]:
        return t(resolved_lang, key)
    return service_type
