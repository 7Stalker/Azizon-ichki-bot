from dataclasses import dataclass
from pathlib import Path

import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None


BASE_DIR = Path(__file__).resolve().parent


def load_env_file(path: Path) -> None:
    if load_dotenv:
        load_dotenv(path)
        return

    if not path.exists():
        return

    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(BASE_DIR / ".env")


def parse_ids(value: str | None) -> set[int]:
    if not value:
        return set()

    ids: set[int] = set()
    for item in value.replace(";", ",").split(","):
        item = item.strip()
        if not item:
            continue
        try:
            ids.add(int(item))
        except ValueError as exc:
            raise ValueError(f"Invalid Telegram user id: {item}") from exc
    return ids


@dataclass(frozen=True)
class Settings:
    bot_token: str
    admin_ids: set[int]
    ceo_ids: set[int]
    super_admin_ids: set[int]
    database_path: Path


def load_settings() -> Settings:
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise RuntimeError("BOT_TOKEN is not set. Create .env and add your Telegram bot token.")

    return Settings(
        bot_token=bot_token,
        admin_ids=parse_ids(os.getenv("ADMIN_IDS")),
        ceo_ids=parse_ids(os.getenv("CEO_IDS")),
        super_admin_ids=parse_ids(os.getenv("SUPER_ADMIN_IDS")),
        database_path=Path(os.getenv("DATABASE_PATH", BASE_DIR / "storage" / "bot.db")),
    )


settings = load_settings()
