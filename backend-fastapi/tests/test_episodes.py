import pytest

from tests.assertions import assert_error


def test_season_episodes_are_ordered(client):
    response = client.get("/api/v1/titles/tt0903747/seasons/1")
    assert response.status_code == 200
    body = response.json()
    assert [item["tconst"] for item in body] == ["tt0959621", "tt1054724"]
    assert body[0]["seasonNumber"] == 1
    assert body[0]["episodeNumber"] == 1
    assert body[0]["primaryTitle"] == "Pilot"
    assert body[0]["startYear"] == 2008
    assert body[0]["runtimeMinutes"] == 58
    assert body[0]["averageRating"] == pytest.approx(9.1)
    assert body[1]["primaryTitle"] == "Cat's in the Bag..."
    assert body[1]["episodeNumber"] == 2


def test_other_season_and_empty_season(client):
    season_two = client.get("/api/v1/titles/tt0903747/seasons/2")
    assert [item["tconst"] for item in season_two.json()] == ["tt0000010"]
    empty = client.get("/api/v1/titles/tt0903747/seasons/3")
    assert empty.status_code == 200
    assert empty.json() == []
    movie = client.get("/api/v1/titles/tt0111161/seasons/1")
    assert movie.status_code == 200
    assert movie.json() == []


def test_season_errors(client):
    missing = client.get("/api/v1/titles/tt9999999/seasons/1")
    assert_error(missing, 404, "Title not found: tt9999999", "/api/v1/titles/tt9999999/seasons/1")
    zero = client.get("/api/v1/titles/tt0903747/seasons/0")
    assert_error(zero, 400, "seasonNumber must be >= 1", "/api/v1/titles/tt0903747/seasons/0")
    text = client.get("/api/v1/titles/tt0903747/seasons/abc")
    assert_error(text, 400, path="/api/v1/titles/tt0903747/seasons/abc")
