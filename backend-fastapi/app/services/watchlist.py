from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.constants import DEFAULT_WATCH_STATUS, MAX_USER_ID_LENGTH, WATCH_STATUSES
from app.exceptions import BadRequestError, NotFoundError
from app.formatting import TCONST_RE, api_title_type, iso_z, split_genres, to_float, to_int
from app.models.catalog import TitleBasic, TitleRating
from app.models.watchlist import UserWatchlist
from app.repositories import titles as title_repo
from app.repositories import watchlist as watchlist_repo
from app.schemas.watchlist import WatchlistCreate, WatchlistItem, WatchlistPatch


def _require_user(user_id: str) -> str:
    if not user_id or not user_id.strip():
        raise BadRequestError("userId is required")
    if len(user_id) > MAX_USER_ID_LENGTH:
        raise BadRequestError(f"userId must be at most {MAX_USER_ID_LENGTH} characters")
    return user_id


def _require_status(status: str) -> str:
    if status not in WATCH_STATUSES:
        options = ", ".join(WATCH_STATUSES)
        raise BadRequestError(f"Invalid status. Expected one of: {options}")
    return status


def _require_title(db: Session, tconst: str) -> None:
    if not TCONST_RE.match(tconst):
        raise BadRequestError(f"Invalid tconst: {tconst}")
    if title_repo.get_title_with_rating(db, tconst) is None:
        raise NotFoundError(f"Title not found: {tconst}")


def _item(row: UserWatchlist, title: TitleBasic, rating: TitleRating | None) -> WatchlistItem:
    return WatchlistItem(
        id=row.id,
        userId=row.user_id,
        tconst=row.tconst,
        status=row.status,
        userRating=row.user_rating,
        addedAt=iso_z(row.added_at),
        primaryTitle=title.primary_title,
        titleType=api_title_type(title.title_type),
        startYear=title.start_year,
        runtimeMinutes=title.runtime_minutes,
        genres=split_genres(title.genres),
        averageRating=to_float(rating.average_rating) if rating else None,
        numVotes=to_int(rating.num_votes) if rating else None,
    )


def _missing_title(exc: IntegrityError) -> bool:
    origin = getattr(exc, "orig", None)
    code = getattr(origin, "sqlstate", None) or getattr(origin, "pgcode", None)
    return code == "23503"


def _load_item(db: Session, row: UserWatchlist) -> WatchlistItem:
    found = title_repo.get_title_with_rating(db, row.tconst)
    if found is None:
        raise NotFoundError(f"Title not found: {row.tconst}")
    title, rating = found
    db.refresh(row)
    return _item(row, title, rating)


def list_watchlist(db: Session, user_id: str, status: str | None) -> list[WatchlistItem]:
    _require_user(user_id)
    if status is not None and status.strip() == "":
        status = None
    if status is not None:
        _require_status(status)
    rows = watchlist_repo.list_entries(db, user_id, status)
    return [_item(row, title, rating) for row, title, rating in rows]


def add_title(db: Session, user_id: str, payload: WatchlistCreate) -> WatchlistItem:
    _require_user(user_id)
    provided = payload.model_dump(exclude_unset=True)
    status = provided.get("status", DEFAULT_WATCH_STATUS)
    if status is None:
        raise BadRequestError("status cannot be null")
    _require_status(status)
    _require_title(db, payload.tconst)
    try:
        row = watchlist_repo.upsert(db, user_id, payload.tconst, status)
    except IntegrityError as exc:
        db.rollback()
        if _missing_title(exc):
            raise NotFoundError(f"Title not found: {payload.tconst}") from exc
        raise
    return _load_item(db, row)


def update_title(db: Session, user_id: str, tconst: str, payload: WatchlistPatch) -> WatchlistItem:
    _require_user(user_id)
    if not TCONST_RE.match(tconst):
        raise BadRequestError(f"Invalid tconst: {tconst}")
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise BadRequestError("At least one of status or userRating is required")
    if "status" in changes:
        if changes["status"] is None:
            raise BadRequestError("status cannot be null")
        _require_status(changes["status"])
    if "userRating" in changes and changes["userRating"] is not None:
        rating = changes["userRating"]
        if isinstance(rating, bool) or not isinstance(rating, int) or rating < 1 or rating > 10:
            raise BadRequestError("userRating must be an integer between 1 and 10")
    row = watchlist_repo.get_entry(db, user_id, tconst)
    if row is None:
        raise NotFoundError(f"Watchlist entry not found: {tconst}")
    if "status" in changes:
        row.status = changes["status"]
    if "userRating" in changes:
        row.user_rating = changes["userRating"]
    db.flush()
    return _load_item(db, row)


def remove_title(db: Session, user_id: str, tconst: str) -> None:
    _require_user(user_id)
    if not TCONST_RE.match(tconst):
        raise BadRequestError(f"Invalid tconst: {tconst}")
    row = watchlist_repo.get_entry(db, user_id, tconst)
    if row is None:
        raise NotFoundError(f"Watchlist entry not found: {tconst}")
    watchlist_repo.delete_entry(db, row)
