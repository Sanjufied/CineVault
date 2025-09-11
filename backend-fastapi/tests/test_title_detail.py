import pytest

from tests.assertions import assert_error


def test_title_detail_movie(client):
    response = client.get("/api/v1/titles/tt1375666")
    assert response.status_code == 200
    body = response.json()
    assert body["tconst"] == "tt1375666"
    assert body["primaryTitle"] == "Inception"
    assert body["originalTitle"] == "Inception"
    assert body["titleType"] == "movie"
    assert body["startYear"] == 2010
    assert body["endYear"] is None
    assert body["runtimeMinutes"] == 148
    assert body["genres"] == ["Action", "Adventure", "Sci-Fi"]
    assert body["isAdult"] is False
    assert body["rating"]["averageRating"] == pytest.approx(8.8)
    assert body["rating"]["numVotes"] == 2589120
    assert [credit["ordering"] for credit in body["credits"]] == [1, 3, 4]
    assert body["credits"][0] == {
        "ordering": 1,
        "nconst": "nm0000138",
        "primaryName": "Leonardo DiCaprio",
        "category": "actor",
        "characters": ["Cobb"],
    }
    assert body["credits"][2]["category"] == "director"
    assert body["credits"][2]["characters"] == []
    assert body["credits"][2]["primaryName"] == "Christopher Nolan"


def test_title_detail_parses_character_apostrophe(client):
    response = client.get("/api/v1/titles/tt0111161")
    freeman = next(credit for credit in response.json()["credits"] if credit["nconst"] == "nm0000151")
    assert freeman["characters"] == ["Ellis Boyd 'Red' Redding"]


def test_title_detail_series_end_year_and_episode_type(client):
    series = client.get("/api/v1/titles/tt0903747")
    assert series.json()["titleType"] == "tvSeries"
    assert series.json()["endYear"] == 2013
    episode = client.get("/api/v1/titles/tt0959621")
    assert episode.json()["titleType"] == "tvEpisode"
    mini = client.get("/api/v1/titles/tt0185906")
    assert mini.json()["titleType"] == "tvMiniSeries"


def test_title_detail_unrated_and_adult(client):
    unrated = client.get("/api/v1/titles/tt0000004")
    assert unrated.status_code == 200
    assert unrated.json()["rating"] is None
    assert unrated.json()["credits"] == []
    adult = client.get("/api/v1/titles/tt0000003")
    assert adult.status_code == 200
    assert adult.json()["isAdult"] is True


def test_title_detail_caps_credits_at_fifteen(client):
    response = client.get("/api/v1/titles/tt0000005")
    credits = response.json()["credits"]
    assert [credit["ordering"] for credit in credits] == list(range(1, 16))
    assert credits[0]["primaryName"] == "Cast Member 01"
    assert credits[0]["characters"] == ["Role 01"]
    assert all(credit["ordering"] != 16 for credit in credits)


def test_title_detail_missing_and_invalid(client):
    missing = client.get("/api/v1/titles/tt9999999")
    assert_error(missing, 404, "Title not found: tt9999999", "/api/v1/titles/tt9999999")
    invalid = client.get("/api/v1/titles/tt12")
    assert_error(invalid, 400, "Invalid tconst: tt12", "/api/v1/titles/tt12")
