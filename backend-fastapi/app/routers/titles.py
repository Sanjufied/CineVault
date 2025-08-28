from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorBody
from app.schemas.titles import Episode, RankedTitle, TitleDetail, TitlePage
from app.services import titles as title_service

router = APIRouter(prefix="/titles", tags=["Titles"])

ERRORS = {
    400: {"model": ErrorBody},
    404: {"model": ErrorBody},
    500: {"model": ErrorBody},
}


@router.get("/search", response_model=TitlePage, responses=ERRORS)
def search_titles(
    q: str | None = Query(default=None),
    type: str | None = Query(default=None),
    genre: str | None = Query(default=None),
    minRating: float | None = Query(default=None),
    yearFrom: int | None = Query(default=None),
    yearTo: int | None = Query(default=None),
    page: int = Query(default=0),
    size: int = Query(default=20),
    db: Session = Depends(get_db),
) -> TitlePage:
    return title_service.search_titles(
        db,
        q=q,
        title_type=type,
        genre=genre,
        year_from=yearFrom,
        year_to=yearTo,
        min_rating=minRating,
        page=page,
        size=size,
    )


@router.get("/top-rated", response_model=list[RankedTitle], responses=ERRORS)
def top_rated(
    type: str | None = Query(default=None),
    genre: str | None = Query(default=None),
    minVotes: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> list[RankedTitle]:
    return title_service.top_rated(db, title_type=type, genre=genre, min_votes=minVotes)


@router.get("/{tconst}", response_model=TitleDetail, responses=ERRORS)
def get_title(tconst: str, db: Session = Depends(get_db)) -> TitleDetail:
    return title_service.get_title(db, tconst)


@router.get("/{tconst}/seasons/{seasonNumber}", response_model=list[Episode], responses=ERRORS)
def list_season(tconst: str, seasonNumber: int, db: Session = Depends(get_db)) -> list[Episode]:
    return title_service.list_season(db, tconst, seasonNumber)
