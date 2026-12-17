"""aiohttp web server powering the UstaTop Zarafshon Telegram Mini App."""

from __future__ import annotations

import html
import uuid
from pathlib import Path
from typing import Any

from aiohttp import web
from aiogram import Bot

from bot.config import Config
from bot.database import Database
from bot.i18n import normalize_lang, t
from bot.notifications import (
    format_price_uzs,
    notify_admins_part_inquiry,
    notify_user_admin_reply,
    notify_user_status_change,
)
from webapp.auth import InitDataError, verify_telegram_init_data

STATIC_DIR = Path(__file__).parent / "static"
DB_KEY = web.AppKey("db", Database)
CONFIG_KEY = web.AppKey("config", Config)
BOT_KEY = web.AppKey("bot", Bot | None)

VALID_CATEGORIES = {
    "storage",
    "ram",
    "display",
    "power",
    "keyboard",
    "cooling",
    "network",
    "printer",
    "service",
}
VALID_STOCK = {"in_stock", "on_order", "out_of_stock"}
VALID_TICKET_STATUS = {"new", "in_progress", "answered", "closed"}
ALLOWED_IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


def _validate_image_url(raw: str) -> str:
    url = raw.strip()
    if not url:
        return ""
    if url.startswith(("https://", "http://", "/uploads/")):
        return url[:2000]
    raise ValueError("image_url must start with https://, http://, or /uploads/")


def _validate_part_payload(payload: dict[str, Any]) -> dict[str, Any]:
    category = str(payload.get("category", "service")).strip()
    if category not in VALID_CATEGORIES:
        category = "service"

    name_uz = str(payload.get("name_uz", "")).strip()
    name_ru = str(payload.get("name_ru", "")).strip() or name_uz
    if not name_uz:
        name_uz = name_ru
    if len(name_uz) < 2 or len(name_ru) < 2:
        raise ValueError("Product name must be at least 2 characters")

    description_uz = str(payload.get("description_uz", "")).strip()
    description_ru = str(payload.get("description_ru", "")).strip() or description_uz
    if not description_uz:
        description_uz = description_ru

    try:
        price_uzs = int(payload.get("price_uzs"))
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid price_uzs") from exc
    if price_uzs <= 0:
        raise ValueError("price_uzs must be positive")

    stock_status = str(payload.get("stock_status", "in_stock")).strip()
    if stock_status not in VALID_STOCK:
        stock_status = "in_stock"

    try:
        warranty_months = int(payload.get("warranty_months", 3))
    except (TypeError, ValueError):
        warranty_months = 3
    warranty_months = max(0, min(warranty_months, 60))

    image_url = _validate_image_url(str(payload.get("image_url", "")))

    return {
        "category": category,
        "name_ru": name_ru,
        "name_uz": name_uz,
        "description_ru": description_ru,
        "description_uz": description_uz,
        "price_uzs": price_uzs,
        "stock_status": stock_status,
        "warranty_months": warranty_months,
        "image_url": image_url,
    }


def create_webapp(
    db: Database,
    config: Config,
    bot: Bot | None = None,
) -> web.Application:
    """Create and configure the aiohttp web application for the Mini App."""
    app = web.Application(client_max_size=MAX_UPLOAD_BYTES + 1024 * 64)
    app[DB_KEY] = db
    app[CONFIG_KEY] = config
    app[BOT_KEY] = bot

    uploads_dir = config.db_path.parent / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    def _verify_admin(init_data: str) -> tuple[dict[str, Any] | None, web.Response | None]:
        try:
            verified = verify_telegram_init_data(init_data, config.bot_token)
        except InitDataError as exc:
            return None, web.json_response({"error": str(exc)}, status=401)
        user_id = int(verified["user"]["id"])
        if user_id not in config.admin_ids:
            return None, web.json_response({"error": "Admin access required"}, status=403)
        return verified["user"], None

    async def handle_index(_request: web.Request) -> web.FileResponse:
        return web.FileResponse(STATIC_DIR / "index.html")

    async def handle_health(_request: web.Request) -> web.Response:
        return web.json_response({"status": "ok", "service": "ustatop-zarafshon"})

    async def handle_auth(request: web.Request) -> web.Response:
        try:
            payload: dict[str, Any] = await request.json()
        except Exception:
            return web.json_response({"is_admin": False}, status=400)
        init_data = str(payload.get("initData", ""))
        try:
            verified = verify_telegram_init_data(init_data, config.bot_token)
        except InitDataError:
            return web.json_response({"is_admin": False}, status=200)
        uid = int(verified["user"]["id"])
        return web.json_response(
            {"is_admin": uid in config.admin_ids, "user_id": uid}
        )

    async def handle_list_parts(request: web.Request) -> web.Response:
        category = request.query.get("category", "all").strip()
        search = request.query.get("search", "").strip()
        parts = await db.list_spare_parts(category=category, search=search)
        return web.json_response({"parts": parts})

    async def handle_create_inquiry(request: web.Request) -> web.Response:
        try:
            payload: dict[str, Any] = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON body"}, status=400)

        init_data = str(payload.get("initData", ""))
        try:
            verified = verify_telegram_init_data(init_data, config.bot_token)
        except InitDataError as exc:
            return web.json_response({"error": str(exc)}, status=401)

        raw_items = payload.get("items")
        resolved_items: list[dict[str, Any]] = []

        if isinstance(raw_items, list) and raw_items:
            for entry in raw_items[:20]:
                try:
                    pid = int(entry.get("part_id"))
                    qty = max(1, min(int(entry.get("qty", 1)), 50))
                except (AttributeError, TypeError, ValueError):
                    continue
                part = await db.get_spare_part(pid)
                if part:
                    resolved_items.append({"part": part, "qty": qty})
        elif "part_id" in payload:
            try:
                pid = int(payload.get("part_id"))
            except (TypeError, ValueError):
                return web.json_response({"error": "Invalid part_id"}, status=400)
            part = await db.get_spare_part(pid)
            if part:
                resolved_items.append({"part": part, "qty": 1})

        if not resolved_items:
            return web.json_response({"error": "Spare part not found"}, status=404)

        note = str(payload.get("note", "")).strip()[:500]
        tg_user = verified["user"]
        user_id = int(tg_user["id"])

        db_user = await db.get_user(user_id)
        if not db_user:
            first = str(tg_user.get("first_name", "")).strip()
            last = str(tg_user.get("last_name", "")).strip()
            full_name = f"{first} {last}".strip() or f"User {user_id}"
            lang = normalize_lang(
                "ru" if tg_user.get("language_code") == "ru" else "uz"
            )
            db_user = await db.upsert_user(
                user_id=user_id,
                username=tg_user.get("username"),
                full_name=full_name,
                phone="—",
                address="Zarafshon (Mini App)",
                language=lang,
            )

        user_lang = normalize_lang(db_user["language"])
        total_uzs = sum(it["part"]["price_uzs"] * it["qty"] for it in resolved_items)
        summary_lines = []
        for it in resolved_items:
            p = it["part"]
            pname = p["name_ru"] if user_lang == "ru" else (p.get("name_uz") or p["name_ru"])
            qty_prefix = f"{it['qty']}× " if it["qty"] > 1 else ""
            summary_lines.append(
                f"• {qty_prefix}{pname} — {format_price_uzs(p['price_uzs'] * it['qty'])} so‘m"
            )
        summary_text = "\n".join(summary_lines)
        ticket_desc = f"{summary_text}\nJami / Итого: {format_price_uzs(total_uzs)} so‘m"
        if note:
            ticket_desc += f"\nIzoh / Комментарий: {note}"

        ticket = await db.create_ticket(
            user_id=user_id,
            category="parts",
            service_type="visit",
            description=ticket_desc,
        )
        inquiry_id = await db.create_part_inquiry(
            user_id=user_id,
            part_id=resolved_items[0]["part"]["id"],
            note=note,
        )

        if bot is not None:
            await notify_admins_part_inquiry(
                bot=bot,
                config=config,
                tg_user=tg_user,
                db_user=db_user,
                items=resolved_items,
                note=note,
                ticket_id=ticket["id"],
            )
            try:
                await bot.send_message(
                    chat_id=user_id,
                    text=t(
                        user_lang,
                        "miniapp_order_ticket_created",
                        ticket_id=ticket["id"],
                        summary=html.escape(summary_text),
                    ),
                )
            except Exception:
                pass

        return web.json_response(
            {"ok": True, "inquiry_id": inquiry_id, "ticket_id": ticket["id"]}
        )

    async def handle_admin_upload(request: web.Request) -> web.Response:
        init_data = request.headers.get("X-Telegram-Init-Data", "")
        _, err_resp = _verify_admin(init_data)
        if err_resp is not None:
            return err_resp

        reader = await request.multipart()
        field = await reader.next()
        if field is None or field.name != "file":
            return web.json_response({"error": "Missing file field"}, status=400)

        filename = field.filename or "image.jpg"
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_IMAGE_EXTS:
            return web.json_response(
                {"error": "Only JPG, PNG, and WebP images are allowed"}, status=400
            )

        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = await field.read_chunk()
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_UPLOAD_BYTES:
                return web.json_response(
                    {"error": "Image exceeds 5 MB limit"}, status=400
                )
            chunks.append(chunk)

        out_name = f"{uuid.uuid4().hex}{ext}"
        (uploads_dir / out_name).write_bytes(b"".join(chunks))
        return web.json_response({"ok": True, "url": f"/uploads/{out_name}"}, status=201)

    async def handle_admin_create_part(request: web.Request) -> web.Response:
        try:
            payload: dict[str, Any] = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON body"}, status=400)

        _, err_resp = _verify_admin(str(payload.get("initData", "")))
        if err_resp is not None:
            return err_resp

        try:
            fields = _validate_part_payload(payload)
        except ValueError as exc:
            return web.json_response({"error": str(exc)}, status=400)

        part = await db.add_spare_part(**fields)
        return web.json_response({"ok": True, "part": part}, status=201)

    async def handle_admin_update_part(request: web.Request) -> web.Response:
        try:
            part_id = int(request.match_info["part_id"])
        except ValueError:
            return web.json_response({"error": "Invalid part_id"}, status=400)

        try:
            payload: dict[str, Any] = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON body"}, status=400)

        _, err_resp = _verify_admin(str(payload.get("initData", "")))
        if err_resp is not None:
            return err_resp

        try:
            fields = _validate_part_payload(payload)
        except ValueError as exc:
            return web.json_response({"error": str(exc)}, status=400)

        updated = await db.update_spare_part(part_id, **fields)
        if not updated:
            return web.json_response({"error": "Spare part not found"}, status=404)
        return web.json_response({"ok": True, "part": updated})

    async def handle_admin_delete_part(request: web.Request) -> web.Response:
        try:
            part_id = int(request.match_info["part_id"])
        except ValueError:
            return web.json_response({"error": "Invalid part_id"}, status=400)

        init_data = request.headers.get("X-Telegram-Init-Data", "")
        if not init_data:
            try:
                body = await request.json()
                init_data = str(body.get("initData", ""))
            except Exception:
                init_data = ""

        _, err_resp = _verify_admin(init_data)
        if err_resp is not None:
            return err_resp

        deleted = await db.delete_spare_part(part_id)
        if not deleted:
            return web.json_response({"error": "Spare part not found"}, status=404)
        return web.json_response({"ok": True})

    async def handle_admin_list_tickets(request: web.Request) -> web.Response:
        init_data = request.headers.get("X-Telegram-Init-Data", "") or request.query.get(
            "initData", ""
        )
        _, err_resp = _verify_admin(init_data)
        if err_resp is not None:
            return err_resp

        scope = request.query.get("scope", "all").strip()
        statuses = ("new", "in_progress", "answered") if scope == "open" else None
        tickets = await db.list_tickets(statuses=statuses, limit=50)
        stats = await db.get_stats()
        return web.json_response({"tickets": tickets, "stats": stats})

    async def handle_admin_update_ticket(request: web.Request) -> web.Response:
        try:
            ticket_id = int(request.match_info["ticket_id"])
        except ValueError:
            return web.json_response({"error": "Invalid ticket_id"}, status=400)

        try:
            payload: dict[str, Any] = await request.json()
        except Exception:
            return web.json_response({"error": "Invalid JSON body"}, status=400)

        admin_user, err_resp = _verify_admin(str(payload.get("initData", "")))
        if err_resp is not None or admin_user is None:
            return err_resp or web.json_response({"error": "Unauthorized"}, status=401)

        ticket = await db.get_ticket(ticket_id)
        if not ticket:
            return web.json_response({"error": "Ticket not found"}, status=404)

        new_status = payload.get("status")
        if isinstance(new_status, str) and new_status in VALID_TICKET_STATUS:
            if new_status != ticket["status"]:
                await db.update_ticket_status(ticket_id, new_status)
                if bot is not None:
                    await notify_user_status_change(bot, ticket, new_status)

        if "final_price_uzs" in payload and payload["final_price_uzs"] not in (None, ""):
            try:
                final_price = int(payload["final_price_uzs"])
                if final_price > 0:
                    await db.set_ticket_final_price(ticket_id, final_price)
            except (TypeError, ValueError):
                return web.json_response({"error": "Invalid final_price_uzs"}, status=400)

        reply_text = str(payload.get("reply_text", "")).strip()
        if reply_text:
            await db.add_ticket_message(
                ticket_id=ticket_id,
                sender_role="admin",
                sender_id=int(admin_user["id"]),
                text=reply_text,
            )
            refreshed = await db.get_ticket(ticket_id)
            if bot is not None and refreshed is not None:
                await notify_user_admin_reply(bot, refreshed, reply_text)

        updated = await db.get_ticket(ticket_id)
        return web.json_response({"ok": True, "ticket": updated})

    app.router.add_get("/", handle_index)
    app.router.add_get("/api/health", handle_health)
    app.router.add_post("/api/auth", handle_auth)
    app.router.add_get("/api/parts", handle_list_parts)
    app.router.add_post("/api/inquiry", handle_create_inquiry)
    app.router.add_post("/api/admin/upload", handle_admin_upload)
    app.router.add_post("/api/admin/parts", handle_admin_create_part)
    app.router.add_put("/api/admin/parts/{part_id}", handle_admin_update_part)
    app.router.add_delete("/api/admin/parts/{part_id}", handle_admin_delete_part)
    app.router.add_get("/api/admin/tickets", handle_admin_list_tickets)
    app.router.add_post("/api/admin/tickets/{ticket_id}/update", handle_admin_update_ticket)
    app.router.add_static("/uploads", uploads_dir)
    app.router.add_static("/static", STATIC_DIR)
    return app
