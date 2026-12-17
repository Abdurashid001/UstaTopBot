# UstaTop Zarafshon — IT Service Telegram Bot & Mini App

Bilingual (**O‘zbekcha** & **Русский**) Telegram bot and Mini App built with Python (`aiogram 3`, `aiohttp`, `aiosqlite`) for IT repair & tech support in **Zarafshon**.

## Features

- **Bilingual (`uz` / `ru`):** Language selection on `/start` and instant switching via menu or `/language`.
- **User Registration:** Full name, phone number (Telegram Contact or manual entry), and Zarafshon microdistrict/address (`1–4 mkr`, `5–8 mkr`, `9–12 mkr`, `13–14 mkr`, `Yangi Zarafshon / Muruntau`).
- **IT Issue Tickets (Location, Photos, Videos & Rating):**
  - Category + Service Format (`🚗 Home Visit` or `🏪 Drop-off / Remote`).
  - Optional Telegram GPS Location (`📍 Joylashuvni yuborish`) for home visits, rendered as Google Maps & Yandex Maps links for admins.
  - Supports multiple **photos and videos**, follow-up replies, and **1–5 ⭐ customer rating + review** when tickets are closed.
- **Contacts & Hours (`/contacts`):** Zarafshon service info and coverage.
- **Admin Panel (`/admin`, `/broadcast`, `/export`):**
  - Inline ticket reply (text, photo, or video), status updates, and final repair price tracking (`💰 Summa kiritish`).
  - Revenue & rating statistics (today, month, total UZS, average stars).
  - **Broadcast (`/broadcast`):** Send text or photo announcements to all registered users.
  - **CSV Export (`/export`):** Export tickets and spare parts catalog to UTF-8 Excel-ready CSV files.
- **Telegram Mini App (Catalog, Cart, Image Upload & Admin Dashboard):**
  - Product photos (`/api/admin/upload`), price sorting, and "In Stock Only" filter.
  - **Cart & Estimate Calculator:** Multi-item orders automatically create a tracked ticket in `tickets` so users and admins can converse directly.
  - **Admin Mode inside Mini App:** Add/edit/delete parts (with image upload) AND manage/reply to tickets right inside the Mini App (`🎫 Arizalar` tab).

## Setup & Local Run

```bash
cp .env.example .env
# Edit .env with BOT_TOKEN, ADMIN_IDS, and HTTPS WEBAPP_URL
.venv/bin/python main.py
```

## 24/7 Production Deployment

### Docker Compose
```bash
docker compose up -d --build
```

### Linux VPS (`systemd`)
Copy `deploy/ustatop.service` to `/etc/systemd/system/ustatop.service`, adjust paths/user, and enable:
```bash
sudo systemctl enable --now ustatop
```

## Running Tests

```bash
.venv/bin/python -m unittest discover -s tests -v
```
# UstaTopBot
