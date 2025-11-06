import pytest

from tests.assertions import assert_error


def credits(body):
    return [(item["tconst"], item["category"]) for item in body["filmography"]]


def test_person_detail(client):
    response = client.get("/api/v1/people/nm0000138")
    assert response.status_code == 200
    body = response.json()
    assert body["nconst"] == "nm0000138"
    assert body["primaryName"] == "Leonardo DiCaprio"
    assert body["birthYear"] == 1974
    assert body["deathYear"] is None
    assert body["primaryProfessions"] == ["actor", "producer"]
    assert len(body["filmography"]) == 1
    credit = body["filmography"][0]
    assert credit["tconst"] == "tt1375666"
    assert credit["primaryTitle"] == "Inception"
    assert credit["startYear"] == 2010
    assert credit["category"] == "actor"
    assert credit["characters"] == ["Cobb"]
    assert credit["averageRating"] == pytest.approx(8.8)


def test_filmography_sort(client):
    by_rating = client.get("/api/v1/people/nm0634240")
    assert by_rating.status_code == 200
    assert credits(by_rating.json()) == [
        ("tt0468569", "director"),
        ("tt1375666", "writer"),
        ("tt1375666", "director"),
    ]
    assert by_rating.json()["primaryProfessions"] == ["writer", "director", "producer"]
    assert by_rating.json()["filmography"][1]["characters"] == []

    by_year = client.get("/api/v1/people/nm0634240", params={"sort": "year"})
    assert credits(by_year.json()) == [
        ("tt1375666", "writer"),
        ("tt1375666", "director"),
        ("tt0468569", "director"),
    ]


def test_person_errors(client):
    missing = client.get("/api/v1/people/nm0000000")
    assert_error(missing, 404, "Person not found: nm0000000", "/api/v1/people/nm0000000")
    invalid = client.get("/api/v1/people/nm12")
    assert_error(invalid, 400, "Invalid nconst: nm12", "/api/v1/people/nm12")
    bad_sort = client.get("/api/v1/people/nm0634240", params={"sort": "votes"})
    assert_error(bad_sort, 400, "Invalid sort. Expected one of: rating, year", "/api/v1/people/nm0634240")
