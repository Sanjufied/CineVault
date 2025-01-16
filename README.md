# CineVault — Movie & TV Catalog (IMDb Clone)

A full-stack Movie & TV Catalog designed for querying millions of titles, cast members, and credits.

## Tech Stack
- **Frontend:** React (Vite)
- **Reference backend:** Python FastAPI (`backend-fastapi`, port 8080)
- **Swap-in backend:** Java Spring Boot (`backend`, same port)
- **Database:** PostgreSQL

## Dataset & Scale
- **Source:** IMDb Non-Commercial Datasets — Direct `.tsv.gz` dumps ([datasets.imdbws.com](https://datasets.imdbws.com)) ready for Postgres `COPY`.
- **Scale:** 10.2M+ titles, 13M cast/crew records, and 58.9M credits.

## Project Structure
```text
CineVault/
├── frontend/                  # React + Vite frontend
├── backend-fastapi/           # FastAPI reference API
├── backend/                   # Spring Boot swap-in API
├── database/                  # PostgreSQL schemas and dataset scripts
├── docker-compose.yml         # Postgres + FastAPI + frontend
├── docker-compose.spring.yml  # Replaces the API image with Spring Boot
└── README.md
```

## Running with Docker Compose
FastAPI is the default API on port 8080. On an empty database it loads a small sample catalog.

```bash
docker compose up --build
```

- Frontend: http://localhost:5173
- API: http://localhost:8080/api/v1
- Postgres: `localhost:5434` (`cinevault` / `postgres` / `password`)

To run the Spring Boot image on the same port instead, stop the stack and start it with the override file. Only one API container can bind port 8080.

```bash
docker compose -f docker-compose.yml -f docker-compose.spring.yml up --build
```

## Contract tests
The pytest suite in `backend-fastapi/tests` is a black-box check of the HTTP contract. Docker must be running.

```bash
cd backend-fastapi
pip install -r requirements-dev.txt
pytest
```

The same cases are ported to `backend/src/test/java` (`@SpringBootTest`, Testcontainers, RestAssured). They pass once the Spring Boot controllers implement this contract.

```bash
cd backend
./mvnw test
```

## Database Setup
- PostgreSQL runs on host port **5434** (container port 5432).
- Schema files are in `database/init/` and are executed automatically on first startup.
- Use the workspace ingestion tool to download/load the IMDb dataset:
  ```bash
  cd ../tools/setup_databases
  python setup_databases.py cinevault reset
  ```
