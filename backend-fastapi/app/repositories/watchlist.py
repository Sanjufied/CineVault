from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.models.catalog import TitleBasic, TitleRating
from app.models.watchlist import UserWatchlist


def upsert(db: Session, user_id: str, tconst: str, status: str) -> UserWatchlist:
    statement = pg_insert(UserWatchlist).values(user_id=user_id, tconst=tconst, status=status)
    statement = statement.on_conflict_do_update(
        index_elements=["user_id", "tconst"],
        set_={"status": statement.excluded.status},
    ).returning(UserWatchlist.id)
    row_id = db.execute(statement).scalar_one()
    row = db.get(UserWatchlist, row_id)
    if row is None:
        raise RuntimeError("watchlist upsert did not return a row")
    return row


def get_entry(db: Session, user_id: str, tconst: str) -> UserWatchlist | None:
    statement = select(UserWatchlist).where(UserWatchlist.user_id == user_id, UserWatchlist.tconst == tconst)
    return db.execute(statement).scalar_one_or_none()


def list_entries(db: Session, user_id: str, status: str | None):
    statement = (
        select(UserWatchlist, TitleBasic, TitleRating)
        .join(TitleBasic, TitleBasic.tconst == UserWatchlist.tconst)
        .outerjoin(TitleRating, TitleRating.tconst == UserWatchlist.tconst)
        .where(UserWatchlist.user_id == user_id)
        .order_by(UserWatchlist.added_at.desc(), UserWatchlist.id.desc())
    )
    if status:
        statement = statement.where(UserWatchlist.status == status)
    return db.execute(statement).all()


def delete_entry(db: Session, row: UserWatchlist) -> None:
    db.delete(row)
    db.flush()
