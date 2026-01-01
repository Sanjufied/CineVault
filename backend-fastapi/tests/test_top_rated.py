import pytest

from tests.assertions import assert_error


def ranks(body):
    return [(item["rank"], item["tconst"]) for item in body]


def test_top_rated_defaults_to_movies_with_vote_floor(client):
    response = client.get("/api/v1/titles/top-rated")
    assert response.status_code == 200
    body = response.json()
    assert ranks(body) == [
        (1, "tt0111161"),
        (2, "tt0468569"),
        (3, "tt1375666"),
        (4, "tt0816692"),
    ]
    assert body[0]["primaryTitle"] == "The Shawshank Redemption"
    assert body[0]["titleType"] == "movie"
    assert body[0]["averageRating"] == pytest.approx(9.3)
    assert body[0]["numVotes"] == 2821398
    assert "tt0000002" not in [item["tconst"] for item in body]
    assert "tt0000003" not in [item["tconst"] for item in body]


def test_top_rated_series_and_genre(client):
    series = client.get("/api/v1/titles/top-rated", params={"type": "tvSeries"})
    assert ranks(series.json()) == [(1, "tt0903747")]
    assert series.json()[0]["genres"] == ["Crime", "Drama", "Thriller"]

    drama = client.get("/api/v1/titles/top-rated", params={"genre": "Drama"})
    assert ranks(drama.json()) == [(1, "tt0111161"), (2, "tt0468569"), (3, "tt0816692")]


def test_top_rated_min_votes_zero_still_hides_adult(client):
    response = client.get("/api/v1/titles/top-rated", params={"minVotes": 0})
    body = response.json()
    assert body[0]["tconst"] == "tt0000002"
    assert body[0]["averageRating"] == pytest.approx(9.9)
    assert "tt0000003" not in [item["tconst"] for item in body]


def test_top_rated_empty_genre(client):
    response = client.get("/api/v1/titles/top-rated", params={"genre": "Western"})
    assert response.status_code == 200
    assert response.json() == []


def test_top_rated_rejects_bad_parameters(client):
    bad_type = client.get("/api/v1/titles/top-rated", params={"type": "short"})
    assert_error(bad_type, 400, "Invalid type. Expected one of: movie, tvSeries", "/api/v1/titles/top-rated")
    bad_votes = client.get("/api/v1/titles/top-rated", params={"minVotes": -1})
    assert_error(bad_votes, 400, "minVotes must be >= 0", "/api/v1/titles/top-rated")
    bad_genre = client.get("/api/v1/titles/top-rated", params={"genre": "Nope"})
    assert_error(bad_genre, 400, "Unknown genre: Nope", "/api/v1/titles/top-rated")
