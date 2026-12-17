import hashlib
import hmac
import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from urllib.parse import urlencode

from aiohttp import MultipartWriter
from aiohttp.streams import StreamReader
from aiohttp.test_utils import make_mocked_request

from bot.config import Config
from bot.database import Database
from webapp.auth import InitDataError, verify_telegram_init_data
from webapp.server import create_webapp


def build_signed_init_data(
    bot_token: str, user: dict, auth_date: int | None = None
) -> str:
    payload = {
        "auth_date": str(auth_date if auth_date is not None else int(time.time())),
        "query_id": "AAHdF6IQAAAAAN0XohDhrOrc",
        "user": json.dumps(user, separators=(",", ":")),
    }
    data_check_string = "\n".join(
        f"{k}={payload[k]}" for k in sorted(payload.keys())
    )
    secret_key = hmac.new(
        b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256
    ).digest()
    signature = hmac.new(
        secret_key, data_check_string.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    payload["hash"] = signature
    return urlencode(payload)


def make_json_request(app, method: str, path: str, body: dict, headers: dict | None = None):
    raw = json.dumps(body).encode("utf-8")
    payload = StreamReader(
        protocol=MagicMock(), limit=2**16, loop=None
    )
    payload.feed_data(raw)
    payload.feed_eof()
    hdrs = {"Content-Type": "application/json"}
    if headers:
        hdrs.update(headers)
    return make_mocked_request(
        method,
        path,
        headers=hdrs,
        payload=payload,
        app=app,
    )


async def make_multipart_upload_request(app, filename: str, content: bytes, init_data: str):
    writer = MultipartWriter("form-data")
    part = writer.append(content, {"Content-Type": "image/png"})
    part.set_content_disposition("form-data", name="file", filename=filename)

    buf = bytearray()

    class _BufWriter:
        async def write(self, chunk: bytes) -> None:
            buf.extend(chunk)

    await writer.write(_BufWriter())
    payload = StreamReader(protocol=MagicMock(), limit=2**20, loop=None)
    payload.feed_data(bytes(buf))
    payload.feed_eof()

    return make_mocked_request(
        "POST",
        "/api/admin/upload",
        headers={
            "Content-Type": f"multipart/form-data; boundary={writer.boundary}",
            "X-Telegram-Init-Data": init_data,
        },
        payload=payload,
        app=app,
    )


class TestInitDataAuth(unittest.TestCase):
    def test_valid_and_invalid_init_data(self) -> None:
        token = "123456:TEST_TOKEN_ABC"
        user = {"id": 42, "first_name": "Timur", "username": "timur_z"}
        signed = build_signed_init_data(token, user)
        parsed = verify_telegram_init_data(signed, token)
        self.assertEqual(parsed["user"]["id"], 42)

        with self.assertRaises(InitDataError):
            verify_telegram_init_data(signed + "tamper", token)

        expired = build_signed_init_data(
            token, user, auth_date=int(time.time()) - 200_000
        )
        with self.assertRaises(InitDataError):
            verify_telegram_init_data(expired, token)


class TestWebAppServer(unittest.IsolatedAsyncioTestCase):
    BOT_TOKEN = "999999:SAMPLE_BOT_TOKEN"
    ADMIN_ID = 824395282

    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self._tmp.name) / "webapp.db")
        await self.db.init()
        await self.db.upsert_user(
            user_id=5001,
            username="dilshod_z",
            full_name="Dilshod",
            phone="+998901112233",
            address="9 mkr, Zarafshon",
            language="uz",
        )
        self.mock_bot = AsyncMock()
        self.config = Config(
            bot_token=self.BOT_TOKEN,
            admin_ids=(self.ADMIN_ID,),
            webapp_url="https://example.com",
            web_host="127.0.0.1",
            web_port=8080,
            db_path=self.db.db_path,
        )
        self.app = create_webapp(db=self.db, config=self.config, bot=self.mock_bot)

    async def asyncTearDown(self) -> None:
        self._tmp.cleanup()

    async def test_health_and_parts_and_index(self) -> None:
        resp = await self.app._handle(make_mocked_request("GET", "/api/health", app=self.app))
        self.assertEqual(resp.status, 200)
        body = json.loads(resp.text)
        self.assertEqual(body["status"], "ok")

        idx = await self.app._handle(make_mocked_request("GET", "/", app=self.app))
        self.assertEqual(idx.status, 200)
        self.assertTrue(Path(idx._path).exists())

        parts_resp = await self.app._handle(
            make_mocked_request("GET", "/api/parts?category=storage", app=self.app)
        )
        self.assertEqual(parts_resp.status, 200)
        parts_json = json.loads(parts_resp.text)
        self.assertGreaterEqual(len(parts_json["parts"]), 2)
        self.assertTrue(all(p["category"] == "storage" for p in parts_json["parts"]))

    async def test_cart_inquiry_creates_ticket_and_notifies(self) -> None:
        bad_req = make_json_request(
            self.app,
            "POST",
            "/api/inquiry",
            {"initData": "invalid", "part_id": 1, "note": "test"},
        )
        bad_resp = await self.app._handle(bad_req)
        self.assertEqual(bad_resp.status, 401)

        signed = build_signed_init_data(
            self.BOT_TOKEN,
            {"id": 5001, "first_name": "Dilshod", "username": "dilshod_z"},
        )
        ok_req = make_json_request(
            self.app,
            "POST",
            "/api/inquiry",
            {
                "initData": signed,
                "items": [{"part_id": 1, "qty": 2}, {"part_id": 2, "qty": 1}],
                "note": "Asus VivoBook",
            },
        )
        ok_resp = await self.app._handle(ok_req)
        self.assertEqual(ok_resp.status, 200)
        data = json.loads(ok_resp.text)
        self.assertTrue(data["ok"])
        self.assertGreaterEqual(data["ticket_id"], 1)

        ticket = await self.db.get_ticket(data["ticket_id"])
        assert ticket is not None
        self.assertEqual(ticket["category"], "parts")
        self.assertIn("Asus VivoBook", ticket["description"])

        # Both admin and user notified
        self.assertEqual(self.mock_bot.send_message.await_count, 2)
        sent_chats = [call.kwargs["chat_id"] for call in self.mock_bot.send_message.await_args_list]
        self.assertIn(self.ADMIN_ID, sent_chats)
        self.assertIn(5001, sent_chats)

    async def test_miniapp_admin_crud_upload_and_tickets(self) -> None:
        user_init = build_signed_init_data(
            self.BOT_TOKEN, {"id": 5001, "first_name": "Dilshod"}
        )
        admin_init = build_signed_init_data(
            self.BOT_TOKEN, {"id": self.ADMIN_ID, "first_name": "Admin"}
        )

        auth_admin = await self.app._handle(
            make_json_request(self.app, "POST", "/api/auth", {"initData": admin_init})
        )
        self.assertTrue(json.loads(auth_admin.text)["is_admin"])

        # Non-admin forbidden
        forbidden = await self.app._handle(
            make_json_request(
                self.app,
                "POST",
                "/api/admin/parts",
                {
                    "initData": user_init,
                    "category": "ram",
                    "name_uz": "Test RAM",
                    "name_ru": "Тест RAM",
                    "price_uzs": 100000,
                },
            )
        )
        self.assertEqual(forbidden.status, 403)

        # Admin image upload
        upload_req = await make_multipart_upload_request(
            self.app, "ssd.png", b"\x89PNG\r\n\x1a\nFAKEPNG", admin_init
        )
        upload_resp = await self.app._handle(upload_req)
        self.assertEqual(upload_resp.status, 201)
        image_url = json.loads(upload_resp.text)["url"]
        self.assertTrue(image_url.startswith("/uploads/"))

        # Admin create with image_url
        created = await self.app._handle(
            make_json_request(
                self.app,
                "POST",
                "/api/admin/parts",
                {
                    "initData": admin_init,
                    "category": "ram",
                    "name_uz": "DDR5 16GB",
                    "name_ru": "DDR5 16ГБ",
                    "description_uz": "Noutbuk uchun",
                    "description_ru": "Для ноутбука",
                    "price_uzs": 650000,
                    "stock_status": "in_stock",
                    "warranty_months": 12,
                    "image_url": image_url,
                },
            )
        )
        self.assertEqual(created.status, 201)
        part_id = json.loads(created.text)["part"]["id"]

        # Admin tickets list & update from Mini App
        ticket = await self.db.create_ticket(
            user_id=5001,
            category="pc",
            description="Ekranda chiziq chiqdi",
        )
        list_req = make_mocked_request(
            "GET",
            "/api/admin/tickets?scope=open",
            headers={"X-Telegram-Init-Data": admin_init},
            app=self.app,
        )
        list_resp = await self.app._handle(list_req)
        self.assertEqual(list_resp.status, 200)
        tickets_payload = json.loads(list_resp.text)
        self.assertEqual(len(tickets_payload["tickets"]), 1)

        upd_req = make_json_request(
            self.app,
            "POST",
            f"/api/admin/tickets/{ticket['id']}/update",
            {
                "initData": admin_init,
                "status": "closed",
                "final_price_uzs": 420000,
                "reply_text": "Tayyor, olib ketishingiz mumkin.",
            },
        )
        upd_resp = await self.app._handle(upd_req)
        self.assertEqual(upd_resp.status, 200)
        upd_ticket = json.loads(upd_resp.text)["ticket"]
        self.assertEqual(upd_ticket["status"], "closed")
        self.assertEqual(upd_ticket["final_price_uzs"], 420000)

        # Admin delete part
        deleted = await self.app._handle(
            make_json_request(
                self.app,
                "DELETE",
                f"/api/admin/parts/{part_id}",
                {"initData": admin_init},
                headers={"X-Telegram-Init-Data": admin_init},
            )
        )
        self.assertEqual(deleted.status, 200)
        self.assertIsNone(await self.db.get_spare_part(part_id))


if __name__ == "__main__":
    unittest.main()
