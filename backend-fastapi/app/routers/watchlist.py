from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorBody
from app.schemas.watchlist import WatchlistCreate, WatchlistItem, WatchlistPatch
from app.services import watchlist as watchlist_service

router = APIRouter(prefix="/users", tags=["Watchlist"])

ERRORS = {
    400: {"model": ErrorBody},
    404: {"model": ErrorBody},
    500: {"model": ErrorBody},
}


@router.get("/{userId}/watchlist", response_model=list[WatchlistItem], responses=ERRORS)
def list_watchlist(
    userId: str,
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[WatchlistItem]:
    return watchlist_service.list_watchlist(db, userId, status)


@router.post("/{userId}/watchlist", response_model=WatchlistItem, status_code=201, responses=ERRORS)
def add_title(userId: str, payload: WatchlistCreate, db: Session = Depends(get_db)) -> WatchlistItem:
    return watchlist_service.add_title(db, userId, payload)


@router.patch("/{userId}/watchlist/{tconst}", response_model=WatchlistItem, responses=ERRORS)
def update_title(
    userId: str,
    tconst: str,
    payload: WatchlistPatch,
    db: Session = Depends(get_db),
) -> WatchlistItem:
    return watchlist_service.update_title(db, userId, tconst, payload)


@router.delete("/{userId}/watchlist/{tconst}", status_code=204, responses=ERRORS)
def remove_title(userId: str, tconst: str, db: Session = Depends(get_db)) -> Response:
    watchlist_service.remove_title(db, userId, tconst)
    return Response(status_code=204)
