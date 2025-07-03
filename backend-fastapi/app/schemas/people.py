from pydantic import BaseModel


class FilmCredit(BaseModel):
    tconst: str
    primaryTitle: str | None
    startYear: int | None
    category: str | None
    characters: list[str]
    averageRating: float | None


class PersonDetail(BaseModel):
    nconst: str
    primaryName: str | None
    birthYear: int | None
    deathYear: int | None
    primaryProfessions: list[str]
    filmography: list[FilmCredit]
