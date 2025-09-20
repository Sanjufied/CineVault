import logging
import time
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import Engine

from app.sql_script import execute_script

logger = logging.getLogger("cinevault")

RESOURCES = Path(__file__).resolve().parent / "resources"
WATCHLIST_SQL = RESOURCES / "watchlist.sql"
SAMPLE_SQL = RESOURCES / "sample.sql"


def wait_for_database(engine: Engine, attempts: int = 20) -> None:
    last_error: Exception | None = None
    for _ in range(attempts):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception as exc:
            last_error = exc
            time.sleep(1)
    raise RuntimeError("database is not ready") from last_error


def ensure_watchlist(engine: Engine) -> None:
    execute_script(engine, WATCHLIST_SQL.read_text(encoding="utf-8"))


def seed_if_empty(engine: Engine) -> None:
    with engine.connect() as connection:
        count = connection.execute(text("SELECT COUNT(*) FROM title_basics")).scalar()
    if count:
        logger.info("title_basics already has %s rows; skipping sample seed", count)
        return
    execute_script(engine, SAMPLE_SQL.read_text(encoding="utf-8"))
    logger.info("loaded sample catalog data")


def prepare_database(engine: Engine, seed_sample: bool) -> None:
    wait_for_database(engine)
    ensure_watchlist(engine)
    if seed_sample:
        seed_if_empty(engine)
