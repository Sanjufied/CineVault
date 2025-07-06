import re

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from app.constants import CREDIT_LIMIT, TOP_RATED_LIMIT
from app.formatting import like_contains, like_prefix
from app.models.catalog import NameBasic, TitleBasic, TitleEpisode, TitlePrincipal, TitleRating


def exclude_adult():
    return or_(TitleBasic.is_adult == 0, TitleBasic.is_adult.is_(None))


def _genre_match(token: str):
    pattern = rf"(^|,)\s*{re.escape(token)}\s*(,|$)"
    return TitleBasic.genres.op("~*")(pattern)


def _search_statement(q, db_type, genre, year_from, year_to, min_rating):
    filters = [exclude_adult()]
    if db_type:
        filters.append(TitleBasic.title_type == db_type)
    if genre:
        filters.append(_genre_match(genre))
    if year_from is not None:
        filters.append(TitleBasic.start_year >= year_from)
    if year_to is not None:
        filters.append(TitleBasic.start_year <= year_to)
    if q:
        filters.append(TitleBasic.primary_title.ilike(like_contains(q), escape="\\"))
    if min_rating is not None:
        filters.append(TitleRating.average_rating >= min_rating)

    statement = (
        select(TitleBasic, TitleRating)
        .outerjoin(TitleRating, TitleRating.tconst == TitleBasic.tconst)
        .where(*filters)
    )
    return statement, filters


def search_titles(
    db: Session,
    *,
    q: str | None,
    db_type: str | None,
    genre: str | None,
    year_from: int | None,
    year_to: int | None,
    min_rating: float | None,
    page: int,
    size: int,
) -> tuple[list[tuple[TitleBasic, TitleRating | None]], int]:
    statement, filters = _search_statement(q, db_type, genre, year_from, year_to, min_rating)
    count_statement = (
        select(func.count())
        .select_from(TitleBasic)
        .outerjoin(TitleRating, TitleRating.tconst == TitleBasic.tconst)
        .where(*filters)
    )
    total = int(db.scalar(count_statement) or 0)

    if q:
        lowered = q.lower()
        relevance = case(
            (func.lower(TitleBasic.primary_title) == lowered, 0),
            (func.lower(TitleBasic.primary_title).like(like_prefix(lowered), escape="\\"), 1),
            else_=2,
        )
        statement = statement.order_by(
            relevance,
            TitleRating.average_rating.desc().nulls_last(),
            TitleRating.num_votes.desc().nulls_last(),
            TitleBasic.tconst.asc(),
        )
    else:
        statement = statement.order_by(
            TitleRating.average_rating.desc().nulls_last(),
            TitleRating.num_votes.desc().nulls_last(),
            TitleBasic.primary_title.asc().nulls_last(),
            TitleBasic.tconst.asc(),
        )

    rows = db.execute(statement.offset(page * size).limit(size)).all()
    return [(row[0], row[1]) for row in rows], total


def get_title_with_rating(db: Session, tconst: str) -> tuple[TitleBasic, TitleRating | None] | None:
    statement = (
        select(TitleBasic, TitleRating)
        .outerjoin(TitleRating, TitleRating.tconst == TitleBasic.tconst)
        .where(TitleBasic.tconst == tconst)
    )
    row = db.execute(statement).first()
    if row is None:
        return None
    return row[0], row[1]


def list_credits(db: Session, tconst: str, limit: int = CREDIT_LIMIT):
    statement = (
        select(TitlePrincipal, NameBasic)
        .outerjoin(NameBasic, NameBasic.nconst == TitlePrincipal.nconst)
        .where(TitlePrincipal.tconst == tconst)
        .order_by(TitlePrincipal.ordering.asc())
        .limit(limit)
    )
    return db.execute(statement).all()


def top_rated(
    db: Session,
    *,
    db_type: str,
    genre: str | None,
    min_votes: int,
    limit: int = TOP_RATED_LIMIT,
):
    filters = [
        TitleBasic.title_type == db_type,
        exclude_adult(),
        TitleRating.num_votes >= min_votes,
    ]
    if genre:
        filters.append(_genre_match(genre))
    statement = (
        select(TitleBasic, TitleRating)
        .join(TitleRating, TitleRating.tconst == TitleBasic.tconst)
        .where(*filters)
        .order_by(
            TitleRating.average_rating.desc().nulls_last(),
            TitleRating.num_votes.desc().nulls_last(),
            TitleBasic.tconst.asc(),
        )
        .limit(limit)
    )
    return db.execute(statement).all()


def list_episodes(db: Session, parent_tconst: str, season_number: int):
    statement = (
        select(TitleEpisode, TitleBasic, TitleRating)
        .join(TitleBasic, TitleBasic.tconst == TitleEpisode.tconst)
        .outerjoin(TitleRating, TitleRating.tconst == TitleEpisode.tconst)
        .where(
            TitleEpisode.parent_tconst == parent_tconst,
            TitleEpisode.season_number == season_number,
        )
        .order_by(TitleEpisode.episode_number.asc().nulls_last(), TitleEpisode.tconst.asc())
    )
    return db.execute(statement).all()
