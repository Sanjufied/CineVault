from uuid import uuid4

import pytest

from tests.assertions import assert_error

TIMESTAMP = __import__("re").compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")


def test_watchlist_create_update_and_delete(client):
    user_id = f"user-{uuid4()}"
    created = client.post(
        f"/api/v1/users/{user_id}/watchlist",
        json={"tconst": "tt1375666", "status": "WANT_TO_WATCH"},
    )
    assert created.status_code == 201
    body = created.json()
    assert body["userId"] == user_id
    assert body["tconst"] == "tt1375666"
    assert body["status"] == "WANT_TO_WATCH"
    assert body["userRating"] is None
    assert body["primaryTitle"] == "Inception"
    assert body["titleType"] == "movie"
    assert body["startYear"] == 2010
    assert body["genres"] == ["Action", "Adventure", "Sci-Fi"]
    assert body["averageRating"] == pytest.approx(8.8)
    assert body["numVotes"] == 2589120
    assert TIMESTAMP.match(body["addedAt"])
    added_at = body["addedAt"]

    again = client.post(
        f"/api/v1/users/{user_id}/watchlist",
        json={"tconst": "tt1375666", "status": "COMPLETED"},
    )
    assert again.status_code == 201
    assert again.json()["status"] == "COMPLETED"
    assert again.json()["userRating"] is None
    assert again.json()["addedAt"] == added_at
    assert again.json()["id"] == body["id"]

    listed = client.get(f"/api/v1/users/{user_id}/watchlist")
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["status"] == "COMPLETED"

    waiting = client.get(f"/api/v1/users/{user_id}/watchlist", params={"status": "WANT_TO_WATCH"})
    assert waiting.json() == []
    done = client.get(f"/api/v1/users/{user_id}/watchlist", params={"status": "COMPLETED"})
    assert len(done.json()) == 1

    rated = client.patch(
        f"/api/v1/users/{user_id}/watchlist/tt1375666",
        json={"userRating": 9},
    )
    assert rated.status_code == 200
    assert rated.json()["status"] == "COMPLETED"
    assert rated.json()["userRating"] == 9
    assert rated.json()["addedAt"] == added_at

    moved = client.patch(
        f"/api/v1/users/{user_id}/watchlist/tt1375666",
        json={"status": "WATCHING"},
    )
    assert moved.json()["status"] == "WATCHING"
    assert moved.json()["userRating"] == 9

    cleared = client.patch(
        f"/api/v1/users/{user_id}/watchlist/tt1375666",
        json={"userRating": None},
    )
    assert cleared.json()["userRating"] is None
    assert cleared.json()["status"] == "WATCHING"

    removed = client.delete(f"/api/v1/users/{user_id}/watchlist/tt1375666")
    assert removed.status_code == 204
    assert removed.content == b""
    assert client.get(f"/api/v1/users/{user_id}/watchlist").json() == []

    missing = client.delete(f"/api/v1/users/{user_id}/watchlist/tt1375666")
    assert_error(missing, 404, "Watchlist entry not found: tt1375666", f"/api/v1/users/{user_id}/watchlist/tt1375666")


def test_watchlist_orders_newest_first_and_isolates_users(client):
    user_id = f"user-{uuid4()}"
    other = f"user-{uuid4()}"
    client.post(f"/api/v1/users/{user_id}/watchlist", json={"tconst": "tt1375666"})
    client.post(f"/api/v1/users/{user_id}/watchlist", json={"tconst": "tt0111161", "status": "WATCHING"})
    client.post(f"/api/v1/users/{other}/watchlist", json={"tconst": "tt0468569"})

    mine = client.get(f"/api/v1/users/{user_id}/watchlist").json()
    assert [item["tconst"] for item in mine] == ["tt0111161", "tt1375666"]
    assert mine[1]["status"] == "WANT_TO_WATCH"
    theirs = client.get(f"/api/v1/users/{other}/watchlist").json()
    assert [item["tconst"] for item in theirs] == ["tt0468569"]


def test_watchlist_validation(client):
    user_id = f"user-{uuid4()}"
    unknown = client.post(f"/api/v1/users/{user_id}/watchlist", json={"tconst": "tt9999999"})
    assert_error(unknown, 404, "Title not found: tt9999999", f"/api/v1/users/{user_id}/watchlist")
    invalid = client.post(f"/api/v1/users/{user_id}/watchlist", json={"tconst": "tt12"})
    assert_error(invalid, 400, "Invalid tconst: tt12", f"/api/v1/users/{user_id}/watchlist")
    bad_status = client.post(
        f"/api/v1/users/{user_id}/watchlist",
        json={"tconst": "tt1375666", "status": "want_to_watch"},
    )
    assert_error(
        bad_status,
        400,
        "Invalid status. Expected one of: WANT_TO_WATCH, WATCHING, COMPLETED",
        f"/api/v1/users/{user_id}/watchlist",
    )
    missing_body = client.post(f"/api/v1/users/{user_id}/watchlist", json={})
    assert_error(missing_body, 400, path=f"/api/v1/users/{user_id}/watchlist")
    assert "tconst" in missing_body.json()["message"]

    empty_filter = client.get(f"/api/v1/users/{user_id}/watchlist", params={"status": "NOPE"})
    assert_error(
        empty_filter,
        400,
        "Invalid status. Expected one of: WANT_TO_WATCH, WATCHING, COMPLETED",
        f"/api/v1/users/{user_id}/watchlist",
    )

    not_saved = client.patch(f"/api/v1/users/{user_id}/watchlist/tt1375666", json={"userRating": 8})
    assert_error(
        not_saved,
        404,
        "Watchlist entry not found: tt1375666",
        f"/api/v1/users/{user_id}/watchlist/tt1375666",
    )

    client.post(f"/api/v1/users/{user_id}/watchlist", json={"tconst": "tt1375666", "status": "COMPLETED"})
    too_high = client.patch(f"/api/v1/users/{user_id}/watchlist/tt1375666", json={"userRating": 11})
    assert_error(
        too_high,
        400,
        "userRating must be an integer between 1 and 10",
        f"/api/v1/users/{user_id}/watchlist/tt1375666",
    )
    too_low = client.patch(f"/api/v1/users/{user_id}/watchlist/tt1375666", json={"userRating": 0})
    assert_error(too_low, 400, "userRating must be an integer between 1 and 10")
    empty_patch = client.patch(f"/api/v1/users/{user_id}/watchlist/tt1375666", json={})
    assert_error(empty_patch, 400, "At least one of status or userRating is required")
    current = client.get(f"/api/v1/users/{user_id}/watchlist").json()[0]
    assert current["status"] == "COMPLETED"
    assert current["userRating"] is None

    long_id = "u" * 65
    too_long = client.get(f"/api/v1/users/{long_id}/watchlist")
    assert_error(too_long, 400, "userId must be at most 64 characters", f"/api/v1/users/{long_id}/watchlist")
