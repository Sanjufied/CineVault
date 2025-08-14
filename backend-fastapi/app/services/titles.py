import math

from sqlalchemy.orm import Session

from app.constants import (
    CREDIT_LIMIT,
    GENRES,
    SEARCH_TYPES,
    TOP_RATED_LIMIT,
    TOP_RATED_MIN_VOTES,
    TOP_RATED_TYPES,
)
from app.exceptions import BadRequestError, NotFoundError
from app.formatting import (
    TCONST_RE,
    api_title_type,
    parse_characters,
    split_genres,
    to_float,
    to_int,
)
from app.models.catalog import TitleBasic, TitleRating
from app.repositories import titles as title_repo
from app.schemas.titles import Credit, Episode, RankedTitle, Rating, TitleCard, TitleDetail, TitlePage


def _clean_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _require_tconst(tconst: str) -> str:
    if not TCONST_RE.match(tconst):
        raise BadRequestError(f"Invalid tconst: {tconst}")
    return tconst


def _normalize_genre(genre: str | None) -> str | None:
    cleaned = _clean_text(genre)
    if cleaned is None:
        return None
    token = cleaned.lower()
    if token not in GENRES:
        raise BadRequestError(f"Unknown genre: {cleaned}")
    return token


def _require_known_type(value: str | None, allowed: dict[str, str]) -> str | None:
    cleaned = _clean_text(value)
    if cleaned is None:
        return None
    if cleaned not in allowed:
        options = ", ".join(allowed)
        raise BadRequestError(f"Invalid type. Expected one of: {options}")
    return allowed[cleaned]


def _card(title: TitleBasic, rating: TitleRating | None) -> TitleCard:
    return TitleCard(
        tconst=title.tconst,
        titleType=api_title_type(title.title_type),
        primaryTitle=title.primary_title,
        startYear=title.start_year,
        runtimeMinutes=title.runtime_minutes,
        genres=split_genres(title.genres),
        averageRating=to_float(rating.average_rating) if rating else None,
        numVotes=to_int(rating.num_votes) if rating else None,
    )


def search_titles(
    db: Session,
    *,
    q: str | None,
    title_type: str | None,
    genre: str | None,
    year_from: int | None,
    year_to: int | None,
    min_rating: float | None,
    page: int,
    size: int,
) -> TitlePage:
    if page < 0:
        raise BadRequestError("page must be >= 0")
    if size < 1 or size > 50:
        raise BadRequestError("size must be between 1 and 50")
    if min_rating is not None and (
        not math.isfinite(min_rating) or min_rating < 0 or min_rating > 10
    ):
        raise BadRequestError("minRating must be between 0 and 10")
    if year_from is not None and year_to is not None and year_from > year_to:
        raise BadRequestError("yearFrom must be less than or equal to yearTo")

    db_type = _require_known_type(title_type, SEARCH_TYPES)
    rows, total = title_repo.search_titles(
        db,
        q=_clean_text(q),
        db_type=db_type,
        genre=_normalize_genre(genre),
        year_from=year_from,
        year_to=year_to,
        min_rating=min_rating,
        page=page,
        size=size,
    )
    return TitlePage(
        content=[_card(title, rating) for title, rating in rows],
        totalElements=total,
        totalPages=math.ceil(total / size) if total else 0,
        number=page,
        size=size,
    )


def get_title(db: Session, tconst: str) -> TitleDetail:
    _require_tconst(tconst)
    found = title_repo.get_title_with_rating(db, tconst)
    if found is None:
        raise NotFoundError(f"Title not found: {tconst}")
    title, rating = found
    credits = []
    for principal, person in title_repo.list_credits(db, tconst, CREDIT_LIMIT):
        credits.append(
            Credit(
                ordering=principal.ordering,
                nconst=principal.nconst,
                primaryName=person.primary_name if person else None,
                category=principal.category,
                characters=parse_characters(principal.characters),
            )
        )
    rating_body = None
    if rating is not None and rating.average_rating is not None and rating.num_votes is not None:
        rating_body = Rating(averageRating=to_float(rating.average_rating), numVotes=to_int(rating.num_votes))
    return TitleDetail(
        tconst=title.tconst,
        primaryTitle=title.primary_title,
        originalTitle=title.original_title,
        titleType=api_title_type(title.title_type),
        startYear=title.start_year,
        endYear=title.end_year,
        runtimeMinutes=title.runtime_minutes,
        genres=split_genres(title.genres),
        isAdult=title.is_adult == 1,
        rating=rating_body,
        credits=credits,
    )


def top_rated(
    db: Session,
    *,
    title_type: str | None,
    genre: str | None,
    min_votes: int | None,
) -> list[RankedTitle]:
    if min_votes is None:
        min_votes = TOP_RATED_MIN_VOTES
    if min_votes < 0:
        raise BadRequestError("minVotes must be >= 0")
    selected = _clean_text(title_type) or "movie"
    if selected not in TOP_RATED_TYPES:
        options = ", ".join(TOP_RATED_TYPES)
        raise BadRequestError(f"Invalid type. Expected one of: {options}")
    rows = title_repo.top_rated(
        db,
        db_type=TOP_RATED_TYPES[selected],
        genre=_normalize_genre(genre),
        min_votes=min_votes,
        limit=TOP_RATED_LIMIT,
    )
    results = []
    for index, (title, rating) in enumerate(rows, start=1):
        results.append(
            RankedTitle(
                rank=index,
                tconst=title.tconst,
                titleType=api_title_type(title.title_type),
                primaryTitle=title.primary_title,
                startYear=title.start_year,
                runtimeMinutes=title.runtime_minutes,
                genres=split_genres(title.genres),
                averageRating=to_float(rating.average_rating),
                numVotes=to_int(rating.num_votes),
            )
        )
    return results


def list_season(db: Session, tconst: str, season_number: int) -> list[Episode]:
    _require_tconst(tconst)
    if season_number < 1:
        raise BadRequestError("seasonNumber must be >= 1")
    if title_repo.get_title_with_rating(db, tconst) is None:
        raise NotFoundError(f"Title not found: {tconst}")
    episodes = []
    for _episode, title, rating in title_repo.list_episodes(db, tconst, season_number):
        episodes.append(
            Episode(
                tconst=title.tconst,
                seasonNumber=_episode.season_number,
                episodeNumber=_episode.episode_number,
                primaryTitle=title.primary_title,
                startYear=title.start_year,
                runtimeMinutes=title.runtime_minutes,
                averageRating=to_float(rating.average_rating) if rating else None,
            )
        )
    return episodes
