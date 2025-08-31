import pytest

from tests.assertions import assert_error


def tconsts(body):
    return [item["tconst"] for item in body["content"]]


def test_search_defaults_and_excludes_adult(client):
    response = client.get("/api/v1/titles/search")
    assert response.status_code == 200
    body = response.json()
    assert body["number"] == 0
    assert body["size"] == 20
    assert body["totalElements"] == 14
    assert body["totalPages"] == 1
    assert len(body["content"]) == 14
    assert "tt0000003" not in tconsts(body)
    assert body["content"][0]["tconst"] == "tt0000002"
    shawshank = next(item for item in body["content"] if item["tconst"] == "tt0111161")
    assert shawshank["titleType"] == "movie"
    assert shawshank["primaryTitle"] == "The Shawshank Redemption"
    assert shawshank["genres"] == ["Drama"]
    assert shawshank["averageRating"] == pytest.approx(9.3)
    assert shawshank["numVotes"] == 2821398
    breaking = next(item for item in body["content"] if item["tconst"] == "tt0903747")
    assert breaking["titleType"] == "tvSeries"


def test_blank_query_is_ignored(client):
    response = client.get("/api/v1/titles/search", params={"q": "   "})
    assert response.status_code == 200
    assert response.json()["totalElements"] == 14


def test_search_relevance_orders_exact_title_before_prefix(client):
    response = client.get("/api/v1/titles/search", params={"q": "Inception"})
    assert response.status_code == 200
    body = response.json()
    assert tconsts(body) == ["tt1375666", "tt0000007"]
    assert body["content"][0]["genres"] == ["Action", "Adventure", "Sci-Fi"]
    assert body["content"][0]["averageRating"] == pytest.approx(8.8)


def test_search_contains_is_case_insensitive(client):
    response = client.get("/api/v1/titles/search", params={"q": "dark knight"})
    assert response.status_code == 200
    assert tconsts(response.json()) == ["tt0468569"]


def test_search_escapes_like_wildcards(client):
    response = client.get("/api/v1/titles/search", params={"q": "%"})
    assert response.status_code == 200
    assert response.json()["totalElements"] == 0
    response = client.get("/api/v1/titles/search", params={"q": "_"})
    assert response.status_code == 200
    assert response.json()["totalElements"] == 0


def test_search_filters_combine(client):
    response = client.get(
        "/api/v1/titles/search",
        params={"type": "movie", "genre": "Sci-Fi", "minRating": 8.5, "yearFrom": 2010, "yearTo": 2014},
    )
    assert response.status_code == 200
    body = response.json()
    assert tconsts(body) == ["tt1375666", "tt0816692"]
    assert body["totalElements"] == 2


def test_search_genre_is_case_insensitive(client):
    upper = client.get("/api/v1/titles/search", params={"genre": "Sci-Fi"})
    lower = client.get("/api/v1/titles/search", params={"genre": "sci-fi"})
    assert tconsts(upper.json()) == tconsts(lower.json())


def test_search_type_values(client):
    movies = client.get("/api/v1/titles/search", params={"type": "movie"})
    assert movies.json()["totalElements"] == 8
    short = client.get("/api/v1/titles/search", params={"type": "short"})
    assert tconsts(short.json()) == ["tt0000001"]
    series = client.get("/api/v1/titles/search", params={"type": "tvSeries"})
    assert tconsts(series.json()) == ["tt0903747"]
    mini = client.get("/api/v1/titles/search", params={"type": "tvMiniSeries"})
    assert tconsts(mini.json()) == ["tt0185906"]
    assert mini.json()["content"][0]["titleType"] == "tvMiniSeries"


def test_search_min_rating_includes_low_vote_titles(client):
    response = client.get("/api/v1/titles/search", params={"type": "movie", "minRating": 9})
    assert tconsts(response.json()) == ["tt0000002", "tt0111161", "tt0468569"]


def test_search_year_window(client):
    response = client.get("/api/v1/titles/search", params={"type": "movie", "yearFrom": 2010, "yearTo": 2012})
    assert tconsts(response.json()) == ["tt1375666", "tt0000007", "tt0000005"]


def test_search_pagination(client):
    first = client.get("/api/v1/titles/search", params={"type": "movie", "page": 0, "size": 2})
    body = first.json()
    assert body["totalElements"] == 8
    assert body["totalPages"] == 4
    assert body["number"] == 0
    assert body["size"] == 2
    assert tconsts(body) == ["tt0000002", "tt0111161"]

    last = client.get("/api/v1/titles/search", params={"type": "movie", "page": 3, "size": 2})
    assert tconsts(last.json()) == ["tt0000005", "tt0000004"]
    assert last.json()["content"][1]["averageRating"] is None
    assert last.json()["content"][1]["numVotes"] is None

    beyond = client.get("/api/v1/titles/search", params={"type": "movie", "page": 4, "size": 2})
    assert beyond.status_code == 200
    assert beyond.json()["content"] == []
    assert beyond.json()["totalElements"] == 8
    assert beyond.json()["number"] == 4


def test_search_rejects_bad_parameters(client):
    cases = [
        ({"size": 51}, "size must be between 1 and 50"),
        ({"size": 0}, "size must be between 1 and 50"),
        ({"page": -1}, "page must be >= 0"),
        ({"type": "Movie"}, "Invalid type. Expected one of: movie, short, tvSeries, tvMiniSeries"),
        ({"genre": "Nope"}, "Unknown genre: Nope"),
        ({"minRating": -0.1}, "minRating must be between 0 and 10"),
        ({"minRating": 10.1}, "minRating must be between 0 and 10"),
        ({"minRating": "NaN"}, "minRating must be between 0 and 10"),
        ({"yearFrom": 2020, "yearTo": 2010}, "yearFrom must be less than or equal to yearTo"),
    ]
    for params, message in cases:
        response = client.get("/api/v1/titles/search", params=params)
        assert_error(response, 400, message, "/api/v1/titles/search")


def test_search_rejects_non_numeric_page(client):
    response = client.get("/api/v1/titles/search", params={"page": "nope"})
    assert_error(response, 400, path="/api/v1/titles/search")
    assert "page" in response.json()["message"]
