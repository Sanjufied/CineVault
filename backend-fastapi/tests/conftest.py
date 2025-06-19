import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import create_engine, text

from app.sql_script import execute_script

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_ROOT.parent
SCHEMA_SQL = REPO_ROOT / "database" / "init" / "01_schema.sql"
WATCHLIST_SQL = REPO_ROOT / "database" / "init" / "02_watchlist.sql"
SAMPLE_SQL = BACKEND_ROOT / "app" / "resources" / "sample.sql"


def _docker(*args: str) -> str:
    result = subprocess.run(["docker", *args], capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise RuntimeError(f"docker {' '.join(args)} failed: {detail}")
    return result.stdout.strip()


def _start_postgres() -> tuple[str, str]:
    name = f"cinevault-pytest-{uuid4().hex[:8]}"
    _docker(
        "run",
        "-d",
        "--name",
        name,
        "-e",
        "POSTGRES_USER=postgres",
        "-e",
        "POSTGRES_PASSWORD=password",
        "-e",
        "POSTGRES_DB=cinevault",
        "-p",
        "127.0.0.1::5432",
        "postgres:16-alpine",
    )
    mapping = _docker("port", name, "5432/tcp").splitlines()[0]
    port = mapping.rsplit(":", 1)[-1]
    return name, f"postgresql+psycopg://postgres:password@127.0.0.1:{port}/cinevault"


def _wait_for_postgres(database_url: str) -> None:
    engine = create_engine(database_url)
    deadline = time.time() + 40
    last_error: Exception | None = None
    try:
        while time.time() < deadline:
            try:
                with engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                return
            except Exception as exc:
                last_error = exc
                time.sleep(0.5)
        raise RuntimeError("postgres did not become ready") from last_error
    finally:
        engine.dispose()


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _wait_for_health(base_url: str, process: subprocess.Popen, log_path: Path) -> None:
    deadline = time.time() + 40
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"API process exited early\n{log_path.read_text(encoding='utf-8', errors='replace')}")
        try:
            response = httpx.get(f"{base_url}/health", timeout=1)
            if response.status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.3)
    output = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
    raise RuntimeError(f"API did not become healthy\n{output}")


@pytest.fixture(scope="session")
def api_base_url():
    for path in (SCHEMA_SQL, WATCHLIST_SQL, SAMPLE_SQL):
        if not path.exists():
            raise RuntimeError(f"missing SQL fixture: {path}")

    log_path = BACKEND_ROOT / "tests" / "api-server.log"
    process = None
    container_name = None
    log_file = None
    try:
        container_name, database_url = _start_postgres()
        _wait_for_postgres(database_url)
        engine = create_engine(database_url)
        execute_script(engine, SCHEMA_SQL.read_text(encoding="utf-8"))
        execute_script(engine, WATCHLIST_SQL.read_text(encoding="utf-8"))
        execute_script(engine, SAMPLE_SQL.read_text(encoding="utf-8"))
        engine.dispose()

        port = _free_port()
        env = os.environ.copy()
        env["DATABASE_URL"] = database_url
        env["CORS_ORIGINS"] = "http://localhost:5173,http://127.0.0.1:5173"
        env["SEED_SAMPLE_DATA"] = "false"
        env["PYTHONPATH"] = str(BACKEND_ROOT)
        env["PYTHONUNBUFFERED"] = "1"
        log_file = log_path.open("w", encoding="utf-8")
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
                "--log-level",
                "warning",
            ],
            cwd=str(BACKEND_ROOT),
            env=env,
            stdout=log_file,
            stderr=subprocess.STDOUT,
        )
        base_url = f"http://127.0.0.1:{port}"
        _wait_for_health(base_url, process, log_path)
        yield base_url
    finally:
        if process is not None and process.poll() is None:
            process.kill()
            process.wait(timeout=10)
        if log_file is not None:
            log_file.close()
        if container_name:
            subprocess.run(["docker", "rm", "-f", container_name], capture_output=True)


@pytest.fixture(scope="session")
def client(api_base_url):
    with httpx.Client(base_url=api_base_url, timeout=30) as http:
        yield http
