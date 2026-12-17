"""Async SQLite database layer for UstaTop Zarafshon."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import aiosqlite

DEFAULT_SPARE_PARTS: tuple[dict[str, Any], ...] = (
    {
        "category": "storage",
        "name_ru": "SSD SATA 2.5\" 256 GB",
        "name_uz": "SSD SATA 2.5\" 256 GB",
        "description_ru": "Ускорение ноутбука или ПК. Подходит для большинства моделей. Установка Windows по запросу.",
        "description_uz": "Noutbuk va kompyuterni tezlashtirish. Ko‘pchilik modellarga mos. Windows o‘rnatish xizmati mavjud.",
        "price_uzs": 320_000,
        "stock_status": "in_stock",
        "warranty_months": 12,
        "image_url": "",
    },
    {
        "category": "storage",
        "name_ru": "SSD NVMe M.2 512 GB",
        "name_uz": "SSD NVMe M.2 512 GB",
        "description_ru": "Высокоскоростной накопитель PCIe 3.0/4.0 для современных ноутбуков и ПК.",
        "description_uz": "Zamonaviy noutbuk va kompyuterlar uchun tezkor PCIe 3.0/4.0 NVMe xotira.",
        "price_uzs": 540_000,
        "stock_status": "in_stock",
        "warranty_months": 12,
        "image_url": "",
    },
    {
        "category": "ram",
        "name_ru": "Оперативная память DDR4 8 GB (ноутбук SO-DIMM)",
        "name_uz": "Tezkor xotira DDR4 8 GB (noutbuk SO-DIMM)",
        "description_ru": "Частота 2666 / 3200 МГц. Увеличивает скорость работы программ и браузера.",
        "description_uz": "2666 / 3200 MHz chastota. Dasturlar va brauzer ishlashini sezilarli tezlashtiradi.",
        "price_uzs": 280_000,
        "stock_status": "in_stock",
        "warranty_months": 12,
        "image_url": "",
    },
    {
        "category": "ram",
        "name_ru": "Оперативная память DDR4 16 GB (ноутбук/ПК)",
        "name_uz": "Tezkor xotira DDR4 16 GB (noutbuk/PK)",
        "description_ru": "3200 МГц для рабочих станций, монтажа и игр.",
        "description_uz": "3200 MHz — montaj, og‘ir dasturlar va o‘yinlar uchun.",
        "price_uzs": 510_000,
        "stock_status": "in_stock",
        "warranty_months": 12,
        "image_url": "",
    },
    {
        "category": "display",
        "name_ru": "Матрица ноутбука 15.6\" Full HD IPS (30 pin)",
        "name_uz": "Noutbuk ekrani (matritsa) 15.6\" Full HD IPS (30 pin)",
        "description_ru": "Матовая IPS-матрица 1920x1080. Замена за 1 час в Зарафшане.",
        "description_uz": "Matoviy 1920x1080 IPS ekran. Zarafshonda 1 soat ichida almashtirib beriladi.",
        "price_uzs": 920_000,
        "stock_status": "in_stock",
        "warranty_months": 6,
        "image_url": "",
    },
    {
        "category": "display",
        "name_ru": "Матрица ноутбука 14.0\" Full HD IPS Slim",
        "name_uz": "Noutbuk ekrani (matritsa) 14.0\" Full HD IPS Slim",
        "description_ru": "Для ультрабуков HP, Lenovo, Asus, Acer, Dell.",
        "description_uz": "HP, Lenovo, Asus, Acer, Dell ultrabuklari uchun mos.",
        "price_uzs": 980_000,
        "stock_status": "on_order",
        "warranty_months": 6,
        "image_url": "",
    },
    {
        "category": "power",
        "name_ru": "Зарядное устройство для ноутбука (65W / 90W)",
        "name_uz": "Noutbuk zaryadlovchisi / blok pitaniya (65W / 90W)",
        "description_ru": "Качественные блоки питания для HP, Asus, Lenovo, Acer, Dell, Type-C.",
        "description_uz": "HP, Asus, Lenovo, Acer, Dell va Type-C noutbuklar uchun sifatli adapterlar.",
        "price_uzs": 240_000,
        "stock_status": "in_stock",
        "warranty_months": 6,
        "image_url": "",
    },
    {
        "category": "power",
        "name_ru": "Аккумулятор (батарея) для ноутбука",
        "name_uz": "Noutbuk akkumulyatori (batareya)",
        "description_ru": "Подбор по модели ноутбука (HP, Lenovo, Asus, Dell, Acer).",
        "description_uz": "Noutbuk modeliga qarab tanlab beriladi (HP, Lenovo, Asus, Dell, Acer).",
        "price_uzs": 460_000,
        "stock_status": "on_order",
        "warranty_months": 6,
        "image_url": "",
    },
    {
        "category": "keyboard",
        "name_ru": "Клавиатура для ноутбука (замена + деталь)",
        "name_uz": "Noutbuk klaviaturasi (detal + o‘rnatish)",
        "description_ru": "Русская/английская раскладка (RU/EN). Для стандартных моделей и с подсветкой.",
        "description_uz": "RU/EN harfli yangi klaviatura. Oddiy va yoritgichli modellar uchun.",
        "price_uzs": 310_000,
        "stock_status": "in_stock",
        "warranty_months": 6,
        "image_url": "",
    },
    {
        "category": "cooling",
        "name_ru": "Кулер охлаждения ноутбука + термопаста MX-4",
        "name_uz": "Noutbuk kuleri (ventilyator) + MX-4 termopasta",
        "description_ru": "Замена шумного вентилятора, полная чистка от пыли и замена термопасты.",
        "description_uz": "Shovqin chiqarayotgan kulerni almashtirish, changdan tozalash va termopasta almashtirish.",
        "price_uzs": 230_000,
        "stock_status": "in_stock",
        "warranty_months": 3,
        "image_url": "",
    },
    {
        "category": "network",
        "name_ru": "Wi-Fi роутер TP-Link Archer C6 (AC1200)",
        "name_uz": "Wi-Fi router TP-Link Archer C6 (AC1200)",
        "description_ru": "Двухдиапазонный 2.4/5 ГГц роутер + настройка на дому в Зарафшане.",
        "description_uz": "2.4/5 GHz ikki diapazonli router + Zarafshonda uyda sozlab berish.",
        "price_uzs": 490_000,
        "stock_status": "in_stock",
        "warranty_months": 12,
        "image_url": "",
    },
    {
        "category": "printer",
        "name_ru": "Картридж HP 85A / Canon 725 + заправка тонером",
        "name_uz": "Kartrij HP 85A / Canon 725 + toner to‘ldirish",
        "description_ru": "Новый совместимый картридж или профессиональная заправка и замена фотобарабана.",
        "description_uz": "Yangi kartrij yoki sifatli toner to‘ldirish va fotobaraban almashtirish.",
        "price_uzs": 140_000,
        "stock_status": "in_stock",
        "warranty_months": 3,
        "image_url": "",
    },
    {
        "category": "service",
        "name_ru": "Чистка ноутбука от пыли + замена термопасты",
        "name_uz": "Noutbukni changdan tozalash + termopasta almashtirish",
        "description_ru": "Устранение перегрева и шума с термопастой Arctic MX-4.",
        "description_uz": "Qizib ketish va shovqinni bartaraf etish (Arctic MX-4 termopasta bilan).",
        "price_uzs": 120_000,
        "stock_status": "in_stock",
        "warranty_months": 3,
        "image_url": "",
    },
)


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class Database:
    """Async SQLite data access object for users, tickets, and spare parts."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    async def _connect(self) -> aiosqlite.Connection:
        conn = await aiosqlite.connect(self.db_path)
        conn.row_factory = aiosqlite.Row
        await conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    async def init(self) -> None:
        """Create database tables if missing, migrate older columns, and seed spare parts."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = await self._connect()
        try:
            await conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    address TEXT NOT NULL,
                    language TEXT NOT NULL DEFAULT 'uz',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    service_type TEXT NOT NULL DEFAULT 'visit',
                    description TEXT NOT NULL,
                    photo_file_ids TEXT NOT NULL DEFAULT '[]',
                    video_file_ids TEXT NOT NULL DEFAULT '[]',
                    latitude REAL,
                    longitude REAL,
                    final_price_uzs INTEGER,
                    rating INTEGER,
                    rating_comment TEXT,
                    status TEXT NOT NULL DEFAULT 'new',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(user_id)
                );

                CREATE TABLE IF NOT EXISTS ticket_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id INTEGER NOT NULL,
                    sender_role TEXT NOT NULL,
                    sender_id INTEGER NOT NULL,
                    text TEXT NOT NULL DEFAULT '',
                    photo_file_id TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS spare_parts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    name_ru TEXT NOT NULL,
                    name_uz TEXT NOT NULL,
                    description_ru TEXT NOT NULL,
                    description_uz TEXT NOT NULL,
                    price_uzs INTEGER NOT NULL,
                    stock_status TEXT NOT NULL DEFAULT 'in_stock',
                    warranty_months INTEGER NOT NULL DEFAULT 3,
                    image_url TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS part_inquiries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    part_id INTEGER,
                    note TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );
                """
            )
            await self._ensure_migrations(conn)
            await conn.commit()
            await self._seed_parts_if_empty(conn)
        finally:
            await conn.close()

    async def _ensure_migrations(self, conn: aiosqlite.Connection) -> None:
        """Safely migrate columns if upgrading from an earlier schema."""
        async with conn.execute("PRAGMA table_info(tickets)") as cur:
            ticket_cols = {row["name"] for row in await cur.fetchall()}

        ticket_migrations = (
            ("service_type", "ALTER TABLE tickets ADD COLUMN service_type TEXT NOT NULL DEFAULT 'visit'"),
            ("video_file_ids", "ALTER TABLE tickets ADD COLUMN video_file_ids TEXT NOT NULL DEFAULT '[]'"),
            ("latitude", "ALTER TABLE tickets ADD COLUMN latitude REAL"),
            ("longitude", "ALTER TABLE tickets ADD COLUMN longitude REAL"),
            ("final_price_uzs", "ALTER TABLE tickets ADD COLUMN final_price_uzs INTEGER"),
            ("rating", "ALTER TABLE tickets ADD COLUMN rating INTEGER"),
            ("rating_comment", "ALTER TABLE tickets ADD COLUMN rating_comment TEXT"),
        )
        for col, ddl in ticket_migrations:
            if col not in ticket_cols:
                await conn.execute(ddl)

        async with conn.execute("PRAGMA table_info(spare_parts)") as cur:
            part_cols = {row["name"] for row in await cur.fetchall()}
        if "name_uz" not in part_cols:
            await conn.execute(
                "ALTER TABLE spare_parts ADD COLUMN name_uz TEXT NOT NULL DEFAULT ''"
            )
            await conn.execute("UPDATE spare_parts SET name_uz = name_ru WHERE name_uz = ''")
        if "description_uz" not in part_cols:
            await conn.execute(
                "ALTER TABLE spare_parts ADD COLUMN description_uz TEXT NOT NULL DEFAULT ''"
            )
            await conn.execute(
                "UPDATE spare_parts SET description_uz = description_ru WHERE description_uz = ''"
            )
        if "image_url" not in part_cols:
            await conn.execute(
                "ALTER TABLE spare_parts ADD COLUMN image_url TEXT NOT NULL DEFAULT ''"
            )

        if "name_en" in part_cols or "description_en" in part_cols:
            await conn.commit()
            await conn.execute("PRAGMA foreign_keys = OFF;")
            await conn.executescript(
                """
                CREATE TABLE spare_parts_new (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    category TEXT NOT NULL,
                    name_ru TEXT NOT NULL,
                    name_uz TEXT NOT NULL,
                    description_ru TEXT NOT NULL,
                    description_uz TEXT NOT NULL,
                    price_uzs INTEGER NOT NULL,
                    stock_status TEXT NOT NULL DEFAULT 'in_stock',
                    warranty_months INTEGER NOT NULL DEFAULT 3,
                    image_url TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                INSERT INTO spare_parts_new (
                    id, category, name_ru, name_uz, description_ru, description_uz,
                    price_uzs, stock_status, warranty_months, image_url, created_at, updated_at
                )
                SELECT
                    id,
                    category,
                    name_ru,
                    CASE WHEN name_uz != '' THEN name_uz ELSE name_ru END,
                    description_ru,
                    CASE WHEN description_uz != '' THEN description_uz ELSE description_ru END,
                    price_uzs,
                    stock_status,
                    warranty_months,
                    COALESCE(image_url, ''),
                    created_at,
                    updated_at
                FROM spare_parts;
                DROP TABLE spare_parts;
                ALTER TABLE spare_parts_new RENAME TO spare_parts;
                """
            )
            await conn.execute("PRAGMA foreign_keys = ON;")

        # Backfill Uzbek text for default seeded rows that still had Russian placeholders
        for item in DEFAULT_SPARE_PARTS:
            await conn.execute(
                """
                UPDATE spare_parts
                SET name_uz = ?, description_uz = ?
                WHERE name_ru = ? AND (name_uz = '' OR name_uz = name_ru)
                """,
                (item["name_uz"], item["description_uz"], item["name_ru"]),
            )

    async def _seed_parts_if_empty(self, conn: aiosqlite.Connection) -> None:
        async with conn.execute("SELECT COUNT(*) AS cnt FROM spare_parts") as cur:
            row = await cur.fetchone()
            if row and row["cnt"] > 0:
                return

        now = _utc_now()
        for item in DEFAULT_SPARE_PARTS:
            await conn.execute(
                """
                INSERT INTO spare_parts (
                    category, name_ru, name_uz, description_ru, description_uz,
                    price_uzs, stock_status, warranty_months, image_url, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["category"],
                    item["name_ru"],
                    item["name_uz"],
                    item["description_ru"],
                    item["description_uz"],
                    item["price_uzs"],
                    item["stock_status"],
                    item["warranty_months"],
                    item["image_url"],
                    now,
                    now,
                ),
            )
        await conn.commit()

    # ------------------------------------------------------------------
    # Users
    # ------------------------------------------------------------------
    async def get_user(self, user_id: int) -> dict[str, Any] | None:
        conn = await self._connect()
        try:
            async with conn.execute(
                "SELECT * FROM users WHERE user_id = ?", (user_id,)
            ) as cur:
                row = await cur.fetchone()
                return dict(row) if row else None
        finally:
            await conn.close()

    async def list_all_users(self) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            async with conn.execute("SELECT * FROM users ORDER BY created_at DESC") as cur:
                rows = await cur.fetchall()
                return [dict(r) for r in rows]
        finally:
            await conn.close()

    async def upsert_user(
        self,
        user_id: int,
        username: str | None,
        full_name: str,
        phone: str,
        address: str,
        language: str,
    ) -> dict[str, Any]:
        now = _utc_now()
        conn = await self._connect()
        try:
            await conn.execute(
                """
                INSERT INTO users (user_id, username, full_name, phone, address, language, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name,
                    phone = excluded.phone,
                    address = excluded.address,
                    language = excluded.language,
                    updated_at = excluded.updated_at
                """,
                (user_id, username, full_name, phone, address, language, now, now),
            )
            await conn.commit()
        finally:
            await conn.close()
        user = await self.get_user(user_id)
        assert user is not None
        return user

    async def set_user_language(self, user_id: int, language: str) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "UPDATE users SET language = ?, updated_at = ? WHERE user_id = ?",
                (language, now, user_id),
            )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    # ------------------------------------------------------------------
    # Tickets & Messages
    # ------------------------------------------------------------------
    async def create_ticket(
        self,
        user_id: int,
        category: str,
        description: str,
        photo_file_ids: list[str] | None = None,
        video_file_ids: list[str] | None = None,
        service_type: str = "visit",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> dict[str, Any]:
        now = _utc_now()
        photos_json = json.dumps(photo_file_ids or [])
        videos_json = json.dumps(video_file_ids or [])
        conn = await self._connect()
        try:
            cur = await conn.execute(
                """
                INSERT INTO tickets (
                    user_id, category, service_type, description,
                    photo_file_ids, video_file_ids, latitude, longitude,
                    status, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'new', ?, ?)
                """,
                (
                    user_id,
                    category,
                    service_type,
                    description,
                    photos_json,
                    videos_json,
                    latitude,
                    longitude,
                    now,
                    now,
                ),
            )
            await conn.commit()
            ticket_id = cur.lastrowid
        finally:
            await conn.close()
        assert ticket_id is not None
        ticket = await self.get_ticket(ticket_id)
        assert ticket is not None
        return ticket

    def _hydrate_ticket(self, row: aiosqlite.Row) -> dict[str, Any]:
        data = dict(row)
        for field in ("photo_file_ids", "video_file_ids"):
            try:
                data[field] = json.loads(data.get(field) or "[]")
            except json.JSONDecodeError:
                data[field] = []
        return data

    async def get_ticket(self, ticket_id: int) -> dict[str, Any] | None:
        conn = await self._connect()
        try:
            async with conn.execute(
                """
                SELECT t.*, u.full_name, u.phone, u.address, u.username, u.language AS user_language
                FROM tickets t
                JOIN users u ON u.user_id = t.user_id
                WHERE t.id = ?
                """,
                (ticket_id,),
            ) as cur:
                row = await cur.fetchone()
                return self._hydrate_ticket(row) if row else None
        finally:
            await conn.close()

    async def list_user_tickets(self, user_id: int, limit: int = 20) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            async with conn.execute(
                """
                SELECT t.*, u.full_name, u.phone, u.address, u.username, u.language AS user_language
                FROM tickets t
                JOIN users u ON u.user_id = t.user_id
                WHERE t.user_id = ?
                ORDER BY t.id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ) as cur:
                rows = await cur.fetchall()
                return [self._hydrate_ticket(r) for r in rows]
        finally:
            await conn.close()

    async def list_tickets(
        self,
        statuses: tuple[str, ...] | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            if statuses:
                placeholders = ",".join("?" for _ in statuses)
                query = f"""
                    SELECT t.*, u.full_name, u.phone, u.address, u.username, u.language AS user_language
                    FROM tickets t
                    JOIN users u ON u.user_id = t.user_id
                    WHERE t.status IN ({placeholders})
                    ORDER BY t.id DESC
                    LIMIT ?
                """
                params: tuple[Any, ...] = (*statuses, limit)
            else:
                query = """
                    SELECT t.*, u.full_name, u.phone, u.address, u.username, u.language AS user_language
                    FROM tickets t
                    JOIN users u ON u.user_id = t.user_id
                    ORDER BY t.id DESC
                    LIMIT ?
                """
                params = (limit,)
            async with conn.execute(query, params) as cur:
                rows = await cur.fetchall()
                return [self._hydrate_ticket(r) for r in rows]
        finally:
            await conn.close()

    async def update_ticket_status(self, ticket_id: int, status: str) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?",
                (status, now, ticket_id),
            )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def set_ticket_final_price(self, ticket_id: int, price_uzs: int) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "UPDATE tickets SET final_price_uzs = ?, updated_at = ? WHERE id = ?",
                (price_uzs, now, ticket_id),
            )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def set_ticket_rating(
        self, ticket_id: int, rating: int, comment: str | None = None
    ) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            if comment is None:
                cur = await conn.execute(
                    "UPDATE tickets SET rating = ?, updated_at = ? WHERE id = ?",
                    (rating, now, ticket_id),
                )
            else:
                cur = await conn.execute(
                    "UPDATE tickets SET rating = ?, rating_comment = ?, updated_at = ? WHERE id = ?",
                    (rating, comment, now, ticket_id),
                )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def add_ticket_message(
        self,
        ticket_id: int,
        sender_role: str,
        sender_id: int,
        text: str = "",
        photo_file_id: str | None = None,
    ) -> int:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                """
                INSERT INTO ticket_messages (ticket_id, sender_role, sender_id, text, photo_file_id, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (ticket_id, sender_role, sender_id, text, photo_file_id, now),
            )
            new_status = "answered" if sender_role == "admin" else "new"
            await conn.execute(
                """
                UPDATE tickets
                SET status = CASE WHEN status = 'closed' THEN 'closed' ELSE ? END,
                    updated_at = ?
                WHERE id = ?
                """,
                (new_status, now, ticket_id),
            )
            await conn.commit()
            assert cur.lastrowid is not None
            return cur.lastrowid
        finally:
            await conn.close()

    async def list_ticket_messages(self, ticket_id: int) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            async with conn.execute(
                """
                SELECT * FROM ticket_messages
                WHERE ticket_id = ?
                ORDER BY id ASC
                """,
                (ticket_id,),
            ) as cur:
                rows = await cur.fetchall()
                return [dict(r) for r in rows]
        finally:
            await conn.close()

    # ------------------------------------------------------------------
    # Spare Parts Catalog & Inquiries
    # ------------------------------------------------------------------
    async def list_spare_parts(
        self,
        category: str | None = None,
        search: str | None = None,
    ) -> list[dict[str, Any]]:
        conn = await self._connect()
        try:
            clauses: list[str] = []
            params: list[Any] = []
            if category and category != "all":
                clauses.append("category = ?")
                params.append(category)
            if search:
                like = f"%{search.strip()}%"
                clauses.append(
                    "(name_ru LIKE ? OR name_uz LIKE ? OR description_ru LIKE ? OR description_uz LIKE ?)"
                )
                params.extend([like, like, like, like])

            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            query = f"""
                SELECT * FROM spare_parts
                {where_sql}
                ORDER BY
                    CASE stock_status
                        WHEN 'in_stock' THEN 0
                        WHEN 'on_order' THEN 1
                        ELSE 2
                    END,
                    id ASC
            """
            async with conn.execute(query, params) as cur:
                rows = await cur.fetchall()
                return [dict(r) for r in rows]
        finally:
            await conn.close()

    async def get_spare_part(self, part_id: int) -> dict[str, Any] | None:
        conn = await self._connect()
        try:
            async with conn.execute(
                "SELECT * FROM spare_parts WHERE id = ?", (part_id,)
            ) as cur:
                row = await cur.fetchone()
                return dict(row) if row else None
        finally:
            await conn.close()

    async def add_spare_part(
        self,
        category: str,
        name_ru: str,
        name_uz: str,
        description_ru: str,
        description_uz: str,
        price_uzs: int,
        stock_status: str = "in_stock",
        warranty_months: int = 3,
        image_url: str = "",
    ) -> dict[str, Any]:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                """
                INSERT INTO spare_parts (
                    category, name_ru, name_uz, description_ru, description_uz,
                    price_uzs, stock_status, warranty_months, image_url, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    category,
                    name_ru,
                    name_uz,
                    description_ru,
                    description_uz,
                    price_uzs,
                    stock_status,
                    warranty_months,
                    image_url,
                    now,
                    now,
                ),
            )
            await conn.commit()
            part_id = cur.lastrowid
        finally:
            await conn.close()
        assert part_id is not None
        part = await self.get_spare_part(part_id)
        assert part is not None
        return part

    async def update_spare_part(
        self,
        part_id: int,
        *,
        category: str,
        name_ru: str,
        name_uz: str,
        description_ru: str,
        description_uz: str,
        price_uzs: int,
        stock_status: str,
        warranty_months: int,
        image_url: str | None = None,
    ) -> dict[str, Any] | None:
        now = _utc_now()
        conn = await self._connect()
        try:
            if image_url is None:
                cur = await conn.execute(
                    """
                    UPDATE spare_parts
                    SET category = ?,
                        name_ru = ?,
                        name_uz = ?,
                        description_ru = ?,
                        description_uz = ?,
                        price_uzs = ?,
                        stock_status = ?,
                        warranty_months = ?,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        category,
                        name_ru,
                        name_uz,
                        description_ru,
                        description_uz,
                        price_uzs,
                        stock_status,
                        warranty_months,
                        now,
                        part_id,
                    ),
                )
            else:
                cur = await conn.execute(
                    """
                    UPDATE spare_parts
                    SET category = ?,
                        name_ru = ?,
                        name_uz = ?,
                        description_ru = ?,
                        description_uz = ?,
                        price_uzs = ?,
                        stock_status = ?,
                        warranty_months = ?,
                        image_url = ?,
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        category,
                        name_ru,
                        name_uz,
                        description_ru,
                        description_uz,
                        price_uzs,
                        stock_status,
                        warranty_months,
                        image_url,
                        now,
                        part_id,
                    ),
                )
            await conn.commit()
            if cur.rowcount == 0:
                return None
        finally:
            await conn.close()
        return await self.get_spare_part(part_id)

    async def update_spare_part_price(self, part_id: int, price_uzs: int) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "UPDATE spare_parts SET price_uzs = ?, updated_at = ? WHERE id = ?",
                (price_uzs, now, part_id),
            )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def update_spare_part_stock(self, part_id: int, stock_status: str) -> bool:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "UPDATE spare_parts SET stock_status = ?, updated_at = ? WHERE id = ?",
                (stock_status, now, part_id),
            )
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def delete_spare_part(self, part_id: int) -> bool:
        conn = await self._connect()
        try:
            cur = await conn.execute("DELETE FROM spare_parts WHERE id = ?", (part_id,))
            await conn.commit()
            return cur.rowcount > 0
        finally:
            await conn.close()

    async def create_part_inquiry(
        self, user_id: int, part_id: int | None, note: str = ""
    ) -> int:
        now = _utc_now()
        conn = await self._connect()
        try:
            cur = await conn.execute(
                "INSERT INTO part_inquiries (user_id, part_id, note, created_at) VALUES (?, ?, ?, ?)",
                (user_id, part_id, note, now),
            )
            await conn.commit()
            assert cur.lastrowid is not None
            return cur.lastrowid
        finally:
            await conn.close()

    async def get_stats(self) -> dict[str, Any]:
        conn = await self._connect()
        try:
            stats: dict[str, Any] = {
                "users": 0,
                "tickets_total": 0,
                "tickets_open": 0,
                "tickets_closed": 0,
                "parts": 0,
                "revenue_total_uzs": 0,
                "revenue_month_uzs": 0,
                "revenue_today_uzs": 0,
                "avg_rating": 0.0,
                "rated_count": 0,
            }
            async with conn.execute("SELECT COUNT(*) FROM users") as cur:
                stats["users"] = (await cur.fetchone())[0]
            async with conn.execute("SELECT COUNT(*) FROM tickets") as cur:
                stats["tickets_total"] = (await cur.fetchone())[0]
            async with conn.execute(
                "SELECT COUNT(*) FROM tickets WHERE status != 'closed'"
            ) as cur:
                stats["tickets_open"] = (await cur.fetchone())[0]
            async with conn.execute(
                "SELECT COUNT(*) FROM tickets WHERE status = 'closed'"
            ) as cur:
                stats["tickets_closed"] = (await cur.fetchone())[0]
            async with conn.execute("SELECT COUNT(*) FROM spare_parts") as cur:
                stats["parts"] = (await cur.fetchone())[0]

            today_prefix = datetime.now(timezone.utc).strftime("%Y-%m-%d")
            month_prefix = datetime.now(timezone.utc).strftime("%Y-%m")

            async with conn.execute(
                "SELECT COALESCE(SUM(final_price_uzs), 0) FROM tickets WHERE final_price_uzs IS NOT NULL"
            ) as cur:
                stats["revenue_total_uzs"] = int((await cur.fetchone())[0] or 0)
            async with conn.execute(
                "SELECT COALESCE(SUM(final_price_uzs), 0) FROM tickets WHERE final_price_uzs IS NOT NULL AND updated_at LIKE ?",
                (f"{month_prefix}%",),
            ) as cur:
                stats["revenue_month_uzs"] = int((await cur.fetchone())[0] or 0)
            async with conn.execute(
                "SELECT COALESCE(SUM(final_price_uzs), 0) FROM tickets WHERE final_price_uzs IS NOT NULL AND updated_at LIKE ?",
                (f"{today_prefix}%",),
            ) as cur:
                stats["revenue_today_uzs"] = int((await cur.fetchone())[0] or 0)
            async with conn.execute(
                "SELECT COUNT(*), COALESCE(AVG(rating), 0) FROM tickets WHERE rating IS NOT NULL"
            ) as cur:
                row = await cur.fetchone()
                stats["rated_count"] = int(row[0] or 0)
                stats["avg_rating"] = round(float(row[1] or 0.0), 2)
            return stats
        finally:
            await conn.close()
