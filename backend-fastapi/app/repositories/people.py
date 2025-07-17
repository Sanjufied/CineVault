from sqlalchemy import select
from sqlalchemy.orm import Session

from app.constants import FILMOGRAPHY_LIMIT
from app.models.catalog import NameBasic, TitleBasic, TitlePrincipal, TitleRating
from app.repositories.titles import exclude_adult


def get_person(db: Session, nconst: str) -> NameBasic | None:
    return db.get(NameBasic, nconst)


def list_filmography(db: Session, nconst: str, sort: str, limit: int = FILMOGRAPHY_LIMIT):
    statement = (
        select(TitlePrincipal, TitleBasic, TitleRating)
        .join(TitleBasic, TitleBasic.tconst == TitlePrincipal.tconst)
        .outerjoin(TitleRating, TitleRating.tconst == TitlePrincipal.tconst)
        .where(TitlePrincipal.nconst == nconst, exclude_adult())
    )
    if sort == "year":
        statement = statement.order_by(
            TitleBasic.start_year.desc().nulls_last(),
            TitleRating.average_rating.desc().nulls_last(),
            TitlePrincipal.ordering.asc(),
            TitlePrincipal.tconst.asc(),
        )
    else:
        statement = statement.order_by(
            TitleRating.average_rating.desc().nulls_last(),
            TitleBasic.start_year.desc().nulls_last(),
            TitlePrincipal.ordering.asc(),
            TitlePrincipal.tconst.asc(),
        )
    return db.execute(statement.limit(limit)).all()
