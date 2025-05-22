"""Shared vocabularies and limits from the CineVault API contract."""

MAX_PAGE_SIZE = 50
DEFAULT_PAGE_SIZE = 20
TOP_RATED_LIMIT = 50
TOP_RATED_MIN_VOTES = 25000
FILMOGRAPHY_LIMIT = 50
CREDIT_LIMIT = 15
MAX_USER_ID_LENGTH = 64

GENRES = frozenset(
    {
        "action",
        "adult",
        "adventure",
        "animation",
        "biography",
        "comedy",
        "crime",
        "documentary",
        "drama",
        "family",
        "fantasy",
        "film-noir",
        "game-show",
        "history",
        "horror",
        "music",
        "musical",
        "mystery",
        "news",
        "reality-tv",
        "romance",
        "sci-fi",
        "short",
        "sport",
        "talk-show",
        "thriller",
        "war",
        "western",
    }
)

GENRE_DISPLAY = {
    "sci-fi": "Sci-Fi",
    "film-noir": "Film-Noir",
    "game-show": "Game-Show",
    "reality-tv": "Reality-TV",
    "talk-show": "Talk-Show",
}

# API type token -> title_basics.title_type
SEARCH_TYPES = {
    "movie": "movie",
    "short": "short",
    "tvSeries": "tvseries",
    "tvMiniSeries": "tvmini",
}

TOP_RATED_TYPES = {
    "movie": "movie",
    "tvSeries": "tvseries",
}

DB_TITLE_TYPES = {
    "movie": "movie",
    "short": "short",
    "video": "video",
    "tvseries": "tvSeries",
    "tvepisode": "tvEpisode",
    "tvmini": "tvMiniSeries",
    "tvmovie": "tvMovie",
    "tvshort": "tvShort",
    "ttspecial": "tvSpecial",
    "videogame": "videoGame",
}

WATCH_STATUSES = ("WANT_TO_WATCH", "WATCHING", "COMPLETED")
DEFAULT_WATCH_STATUS = "WANT_TO_WATCH"
FILMOGRAPHY_SORTS = ("rating", "year")
