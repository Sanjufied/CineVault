from pydantic import BaseModel


class TitleCard(BaseModel):
    tconst: str
    titleType: str | None
    primaryTitle: str | None
    startYear: int | None
    runtimeMinutes: int | None
    genres: list[str]
    averageRating: float | None
    numVotes: int | None


class TitlePage(BaseModel):
    content: list[TitleCard]
    totalElements: int
    totalPages: int
    number: int
    size: int


class Rating(BaseModel):
    averageRating: float
    numVotes: int


class Credit(BaseModel):
    ordering: int
    nconst: str
    primaryName: str | None
    category: str | None
    characters: list[str]


class TitleDetail(BaseModel):
    tconst: str
    primaryTitle: str | None
    originalTitle: str | None
    titleType: str | None
    startYear: int | None
    endYear: int | None
    runtimeMinutes: int | None
    genres: list[str]
    isAdult: bool
    rating: Rating | None
    credits: list[Credit]


class RankedTitle(BaseModel):
    rank: int
    tconst: str
    titleType: str | None
    primaryTitle: str | None
    startYear: int | None
    runtimeMinutes: int | None
    genres: list[str]
    averageRating: float | None
    numVotes: int | None


class Episode(BaseModel):
    tconst: str
    seasonNumber: int | None
    episodeNumber: int | None
    primaryTitle: str | None
    startYear: int | None
    runtimeMinutes: int | None
    averageRating: float | None
