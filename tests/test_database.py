import tempfile
import unittest
from pathlib import Path

from bot.database import DEFAULT_SPARE_PARTS, Database
from bot.handlers.admin import build_parts_csv, build_tickets_csv


class TestDatabase(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db = Database(Path(self._tmp.name) / "test.db")
        await self.db.init()

    async def asyncTearDown(self) -> None:
        self._tmp.cleanup()

    async def test_seeded_parts_and_crud_with_image(self) -> None:
        parts = await self.db.list_spare_parts()
        self.assertEqual(len(parts), len(DEFAULT_SPARE_PARTS))

        storage_parts = await self.db.list_spare_parts(category="storage")
        self.assertTrue(all(p["category"] == "storage" for p in storage_parts))

        nvme_parts = await self.db.list_spare_parts(search="NVMe")
        self.assertEqual(len(nvme_parts), 1)

        added = await self.db.add_spare_part(
            category="ram",
            name_ru="DDR5 16 GB",
            name_uz="DDR5 16 GB (tezkor xotira)",
            description_ru="Для новых ноутбуков",
            description_uz="Yangi noutbuklar uchun",
            price_uzs=650_000,
            image_url="https://example.com/ram.jpg",
        )
        self.assertEqual(added["price_uzs"], 650_000)
        self.assertEqual(added["image_url"], "https://example.com/ram.jpg")

        edited = await self.db.update_spare_part(
            added["id"],
            category="ram",
            name_ru="DDR5 16 GB Pro",
            name_uz="DDR5 16 GB Pro",
            description_ru="Обновлено",
            description_uz="Yangilandi",
            price_uzs=700_000,
            stock_status="on_order",
            warranty_months=12,
            image_url="/uploads/ram.png",
        )
        assert edited is not None
        self.assertEqual(edited["price_uzs"], 700_000)
        self.assertEqual(edited["stock_status"], "on_order")
        self.assertEqual(edited["warranty_months"], 12)
        self.assertEqual(edited["image_url"], "/uploads/ram.png")

        csv_bytes = build_parts_csv([edited])
        self.assertIn("DDR5 16 GB Pro", csv_bytes.decode("utf-8"))

        self.assertTrue(await self.db.delete_spare_part(added["id"]))
        self.assertIsNone(await self.db.get_spare_part(added["id"]))

    async def test_user_ticket_location_video_revenue_and_rating(self) -> None:
        user = await self.db.upsert_user(
            user_id=1001,
            username="zarafshon_user",
            full_name="Alisher Karimov",
            phone="+998901234567",
            address="7 мкр, дом 12",
            language="ru",
        )
        self.assertEqual(user["full_name"], "Alisher Karimov")
        self.assertEqual(len(await self.db.list_all_users()), 1)

        await self.db.set_user_language(1001, "uz")
        refreshed = await self.db.get_user(1001)
        assert refreshed is not None
        self.assertEqual(refreshed["language"], "uz")

        ticket = await self.db.create_ticket(
            user_id=1001,
            category="pc",
            service_type="visit",
            description="Noutbuk ekrani miltillab o'chib qolyapti",
            photo_file_ids=["photo_1"],
            video_file_ids=["video_1"],
            latitude=41.5762,
            longitude=64.2055,
        )
        self.assertEqual(ticket["status"], "new")
        self.assertEqual(ticket["service_type"], "visit")
        self.assertEqual(ticket["photo_file_ids"], ["photo_1"])
        self.assertEqual(ticket["video_file_ids"], ["video_1"])
        self.assertAlmostEqual(ticket["latitude"], 41.5762)
        self.assertAlmostEqual(ticket["longitude"], 64.2055)

        await self.db.add_ticket_message(
            ticket_id=ticket["id"],
            sender_role="admin",
            sender_id=824395282,
            text="Modelini yozib yuboring, usta boradi.",
        )
        t_after_admin = await self.db.get_ticket(ticket["id"])
        assert t_after_admin is not None
        self.assertEqual(t_after_admin["status"], "answered")

        await self.db.set_ticket_final_price(ticket["id"], 250_000)
        await self.db.set_ticket_rating(ticket["id"], 5, comment="Tez va sifatli!")
        await self.db.update_ticket_status(ticket["id"], "closed")

        stats = await self.db.get_stats()
        self.assertEqual(stats["users"], 1)
        self.assertEqual(stats["tickets_total"], 1)
        self.assertEqual(stats["tickets_closed"], 1)
        self.assertEqual(stats["tickets_open"], 0)
        self.assertEqual(stats["revenue_total_uzs"], 250_000)
        self.assertEqual(stats["revenue_today_uzs"], 250_000)
        self.assertEqual(stats["avg_rating"], 5.0)
        self.assertEqual(stats["rated_count"], 1)

        tickets_csv = build_tickets_csv(await self.db.list_tickets())
        decoded = tickets_csv.decode("utf-8")
        self.assertIn("Alisher Karimov", decoded)
        self.assertIn("250000", decoded)
        self.assertIn("Tez va sifatli!", decoded)

    async def test_legacy_name_en_schema_migration(self) -> None:
        import sqlite3

        legacy_path = Path(self._tmp.name) / "legacy.db"
        conn = sqlite3.connect(legacy_path)
        conn.executescript(
            """
            CREATE TABLE spare_parts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                name_ru TEXT NOT NULL,
                name_en TEXT NOT NULL,
                description_ru TEXT NOT NULL,
                description_en TEXT NOT NULL,
                price_uzs INTEGER NOT NULL,
                stock_status TEXT NOT NULL DEFAULT 'in_stock',
                warranty_months INTEGER NOT NULL DEFAULT 3,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            INSERT INTO spare_parts (
                category, name_ru, name_en, description_ru, description_en,
                price_uzs, stock_status, warranty_months, created_at, updated_at
            ) VALUES (
                'storage', 'SSD SATA 2.5" 256 GB', '2.5" SATA SSD 256 GB',
                'Быстрый диск', 'Fast SSD', 320000, 'in_stock', 12,
                '2026-12-10 00:00:00', '2026-12-10 00:00:00'
            );
            """
        )
        conn.commit()
        conn.close()

        migrated_db = Database(legacy_path)
        await migrated_db.init()

        new_part = await migrated_db.add_spare_part(
            category="storage",
            name_ru="SSD sata 128 gb",
            name_uz="SSD sata 128 gb",
            description_ru="Losing",
            description_uz="Yang",
            price_uzs=350000,
            stock_status="on_order",
            warranty_months=6,
            image_url="https://example.com/ssd.jpg",
        )
        self.assertEqual(new_part["price_uzs"], 350000)
        parts = await migrated_db.list_spare_parts()
        self.assertEqual(len(parts), 2)
        self.assertEqual(parts[0]["name_uz"], 'SSD SATA 2.5" 256 GB')


if __name__ == "__main__":
    unittest.main()
