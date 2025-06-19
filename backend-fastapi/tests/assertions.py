import re

TIMESTAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$")
PHRASES = {400: "Bad Request", 404: "Not Found", 500: "Internal Server Error"}


def assert_error(response, status: int, message: str | None = None, path: str | None = None):
    assert response.status_code == status
    assert "application/json" in response.headers["content-type"]
    body = response.json()
    assert set(body) == {"timestamp", "status", "error", "message", "path"}
    assert body["status"] == status
    assert body["error"] == PHRASES[status]
    assert TIMESTAMP.match(body["timestamp"])
    assert body["message"]
    if message is not None:
        assert body["message"] == message
    if path is not None:
        assert body["path"] == path
    return body
