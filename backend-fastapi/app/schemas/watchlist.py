from pydantic import BaseModel

from app.schemas.common import APIModel


class WatchlistCreate(APIModel):
    tconst: str
    status: str | None = None


class WatchlistPatch(APIModel):
    status: str | None = None
    userRating: int | None = None


class WatchlistItem(BaseModel):
    id: int
    userId: str
    tconst: str
    status: str
    userRating: int | None
    addedAt: str
    primaryTitle: str | None
    titleType: str | None
    startYear: int | None
    runtimeMinutes: int | None
    genres: list[str]
    averageRating: float | None
    numVotes: int | None
