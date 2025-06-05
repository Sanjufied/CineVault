import json
import re
from datetime import UTC, datetime

from app.constants import DB_TITLE_TYPES, GENRE_DISPLAY

TCONST_RE = re.compile(r"^tt\d{7,}$")
NCONST_RE = re.compile(r"^nm\d{7,}$")


def display_genre(token: str) -> str:
    lowered = token.strip().lower()
    if lowered in GENRE_DISPLAY:
        return GENRE_DISPLAY[lowered]
    if not lowered:
        return lowered
    return lowered[0].upper() + lowered[1:]


def split_genres(raw: str | None) -> list[str]:
    if not raw:
        return []
    genres = []
    for part in raw.split(","):
        token = part.strip()
        if token:
            genres.append(display_genre(token))
    return genres


def split_csv(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def parse_characters(raw: str | None) -> list[str]:
    if raw is None:
        return []
    text = raw.strip()
    if not text or text == r"\N":
        return []
    if text.startswith("["):
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return [text]
        if isinstance(parsed, list):
            return [str(item) for item in parsed]
    return [text]


def api_title_type(db_value: str | None) -> str | None:
    if db_value is None:
        return None
    return DB_TITLE_TYPES.get(db_value, db_value)


def to_float(value) -> float | None:
    if value is None:
        return None
    return round(float(value), 1)


def to_int(value) -> int | None:
    if value is None:
        return None
    return int(value)


def iso_z(value: datetime) -> str:
    if value.tzinfo is None:
        value = value.replace(tzinfo=UTC)
    value = value.astimezone(UTC)
    millis = value.microsecond // 1000
    return value.strftime("%Y-%m-%dT%H:%M:%S.") + f"{millis:03d}Z"


def like_contains(term: str) -> str:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def like_prefix(term: str) -> str:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"{escaped}%"
