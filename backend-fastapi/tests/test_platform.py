def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_lists_contract_paths(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    paths = set(response.json()["paths"])
    assert {
        "/api/v1/titles/search",
        "/api/v1/titles/top-rated",
        "/api/v1/titles/{tconst}",
        "/api/v1/titles/{tconst}/seasons/{seasonNumber}",
        "/api/v1/people/{nconst}",
        "/api/v1/users/{userId}/watchlist",
        "/api/v1/users/{userId}/watchlist/{tconst}",
    } <= paths


def test_cors_allows_frontend_origin(client):
    response = client.get("/api/v1/titles/tt1375666", headers={"Origin": "http://localhost:5173"})
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"

    preflight = client.options(
        "/api/v1/users/demo-user/watchlist",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert "PATCH" in preflight.headers["access-control-allow-methods"]
    assert preflight.headers["access-control-allow-origin"] == "http://localhost:5173"
