from sqlalchemy.orm import Session

from app.constants import FILMOGRAPHY_LIMIT, FILMOGRAPHY_SORTS
from app.exceptions import BadRequestError, NotFoundError
from app.formatting import NCONST_RE, parse_characters, split_csv, to_float
from app.repositories import people as people_repo
from app.schemas.people import FilmCredit, PersonDetail


def get_person(db: Session, nconst: str, sort: str | None) -> PersonDetail:
    if not NCONST_RE.match(nconst):
        raise BadRequestError(f"Invalid nconst: {nconst}")
    selected = (sort or "rating").strip() or "rating"
    if selected not in FILMOGRAPHY_SORTS:
        options = ", ".join(FILMOGRAPHY_SORTS)
        raise BadRequestError(f"Invalid sort. Expected one of: {options}")
    person = people_repo.get_person(db, nconst)
    if person is None:
        raise NotFoundError(f"Person not found: {nconst}")
    filmography = []
    for principal, title, rating in people_repo.list_filmography(db, nconst, selected, FILMOGRAPHY_LIMIT):
        filmography.append(
            FilmCredit(
                tconst=title.tconst,
                primaryTitle=title.primary_title,
                startYear=title.start_year,
                category=principal.category,
                characters=parse_characters(principal.characters),
                averageRating=to_float(rating.average_rating) if rating else None,
            )
        )
    return PersonDetail(
        nconst=person.nconst,
        primaryName=person.primary_name,
        birthYear=person.birth_year,
        deathYear=person.death_year,
        primaryProfessions=split_csv(person.primary_profession),
        filmography=filmography,
    )
