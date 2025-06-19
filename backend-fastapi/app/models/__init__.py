"""ORM models mapped onto the existing PostgreSQL schema."""

from app.models.catalog import (
    NameBasic,
    TitleAka,
    TitleBasic,
    TitleCrew,
    TitleEpisode,
    TitlePrincipal,
    TitleRating,
)
from app.models.watchlist import UserWatchlist

__all__ = [
    "NameBasic",
    "TitleAka",
    "TitleBasic",
    "TitleCrew",
    "TitleEpisode",
    "TitlePrincipal",
    "TitleRating",
    "UserWatchlist",
]
