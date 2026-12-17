"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    """Configuration for the UstaTop Zarafshon bot and Mini App server."""

    bot_token: str
    admin_ids: tuple[int, ...]
    webapp_url: str
    web_host: str
    web_port: int
    db_path: Path

    @property
    def has_https_webapp(self) -> bool:
        """Return True if WEBAPP_URL is a valid HTTPS URL required by Telegram WebApps."""
        return self.webapp_url.lower().startswith("https://")

    def webapp_url_for_lang(self, lang: str) -> str:
        """Return the Mini App URL with the user's selected language query parameter."""
        sep = "&" if "?" in self.webapp_url else "?"
        return f"{self.webapp_url}{sep}lang={lang}"


def parse_admin_ids(raw: str) -> tuple[int, ...]:
    """Parse a comma-separated string of Telegram user IDs into a tuple of ints."""
    ids: list[int] = []
    for part in raw.split(","):
        cleaned = part.strip()
        if cleaned:
            ids.append(int(cleaned))
    return tuple(dict.fromkeys(ids))


def load_config(env_file: str | Path | None = None) -> Config:
    """Load configuration from `.env` (if present) and process environment."""
    if env_file is not None:
        load_dotenv(dotenv_path=env_file, override=False)
    else:
        load_dotenv(override=False)

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    admin_ids = parse_admin_ids(os.getenv("ADMIN_IDS", ""))
    webapp_url = os.getenv("WEBAPP_URL", "").strip().rstrip("/")
    web_host = os.getenv("WEB_HOST", "0.0.0.0").strip()
    web_port = int(os.getenv("WEB_PORT", "8080").strip())
    db_path = Path(os.getenv("DB_PATH", "data/ustatop.db").strip())

    return Config(
        bot_token=bot_token,
        admin_ids=admin_ids,
        webapp_url=webapp_url,
        web_host=web_host,
        web_port=web_port,
        db_path=db_path,
    )
