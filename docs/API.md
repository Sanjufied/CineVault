# CineVault REST API

> **Status: Expected contract.** Derived from the migration scripts found in `database/` (`init/01_schema.sql`); reconcile once backend controllers land.

## Overview

CineVault is a Movie & TV catalog (IMDb clone) exposing read-only queries over the **IMDb
Non-Commercial Datasets** (`datasets.imdbws.com`, `.tsv.gz` COPY-loaded into PostgreSQL):
**10.2M+ titles, ~13M names, ~58.9M principal credits**.

| | |
|---|---|
| **Base URL (host)** | `http://localhost:8080/api` |
| **Base URL (from frontend container)** | `http://backend:8080/api` |
| **Backend** | Java Spring Boot (port `8080`), all endpoints under `/api` |
| **Frontend** | React + Vite (port `5173`) |
| **Database** | PostgreSQL 16, DB `cinevault` (host port `5434` → container `5432`) |
| **Auth** | None (non-commercial demo) |

All bodies are `application/json; charset=UTF-8`. `GET` is the only method — the API is read-only.

**Storage → JSON mapping** (DB mirrors raw IMDb TSVs, see [`MODELS.md`](./MODELS.md)):
`snake_case` columns → `camelCase` fields; ID columns are `VARCHAR(20)` strings
(`"tt0111161"`, `"nm0000151"`); CSV columns (`genres`, `primary_profession`,
`known_for_titles`, `directors`, `writers`) → string arrays; `INTEGER 0/1` flags
(`is_adult`, `is_original_title`) → booleans; `characters` (JSON-array string) → parsed
array; `NUMERIC(3,1)` → JSON number.

## Conventions

### Pagination

All list endpoints accept `page` (0-based, default `0`) and `size` (default `20`, max `100`;
out-of-range → `400`), and return the standard envelope:

```json
{
  "content": [],
  "page": {
    "number": 0,
    "size": 20,
    "totalElements": 0,
    "totalPages": 0
  }
}
```

### Sorting

Repeatable `sort=field,direction` parameters, e.g. `?sort=averageRating,desc&sort=startYear,asc`.
Direction is `asc` (default) or `desc`. Allowed fields are listed per endpoint; unknown
field or direction → `400`.

### Filtering & free-text search

- `q` performs free-text/prefix search on the endpoint's documented fields
  (`GET /api/titles`: `primary_title`; `GET /api/people`: `primary_name`).
- Typed filters (`titleType`, `genre`, `startYearFrom`, …) combine with AND.
- Enum filters (`titleType`, `category`, `profession`, `region`) must use the documented
  lowercase/uppercase dataset values (appendix below); unknown values → `400`.

### Errors

Non-2xx responses use a single envelope:

```json
{
  "timestamp": "2026-11-25T10:15:30.123Z",
  "status": 404,
  "error": "Not Found",
  "message": "Title not found: tt9999999",
  "path": "/api/titles/tt9999999"
}
```

| Status | When |
|---|---|
| `400 Bad Request` | Invalid/missing parameters (`size > 100`, negative `page`, bad enum, bad `sort`, blank `q` on `/api/search`) |
| `404 Not Found` | Unknown `tconst`/`nconst`, or a missing sub-resource row (e.g. ratings for an unrated title) |
| `500 Internal Server Error` | Unhandled backend/database failure |

### Dates & values

- Timestamps are ISO-8601 UTC (`2026-11-25T10:15:30.123Z`).
- Years are plain integers (`startYear`, `endYear`, `birthYear`, `deathYear`), `null` when
  unknown; `endYear` is `null` for ongoing series.
- `averageRating` 0.0–10.0 (one decimal), `numVotes` ≥ 0; both nullable.
- IDs keep dataset form: `tt`/`nm` + 7 digits.

## Endpoint Summary

### Titles

| Method | Path | Description |
|---|---|---|
| GET | `/api/titles` | Browse/search titles with filters, sorting, pagination |
| GET | `/api/titles/{tconst}` | Full detail for one title |
| GET | `/api/titles/{tconst}/ratings` | Rating and vote count for one title |
| GET | `/api/titles/{tconst}/cast` | Principal cast (resolved names + parsed characters) |
| GET | `/api/titles/{tconst}/crew` | Directors/writers from `title_crew` + other principal crew categories |
| GET | `/api/titles/{tconst}/episodes` | Episodes of a series (season filter, ratings included) |
| GET | `/api/titles/{tconst}/seasons` | Season numbers with episode counts |
| GET | `/api/titles/{tconst}/akas` | Alternate titles (region filter) |

### People

| Method | Path | Description |
|---|---|---|
| GET | `/api/people` | Search/browse people by name, profession, birth year |
| GET | `/api/people/{nconst}` | Person detail with `knownForTitles` resolved to title summaries |
| GET | `/api/people/{nconst}/credits` | Credits from `title_principals` joined with title info |

### Genres / Search / Stats

| Method | Path | Description |
|---|---|---|
| GET | `/api/genres` | Distinct genres with title counts |
| GET | `/api/search` | Combined top-N titles + people for one query |
| GET | `/api/stats/top-rated` | Top-rated titles by type/genre with minimum-vote threshold |
| GET | `/api/stats/summary` | Catalog-wide counts (titles by type, people, rated titles) |

---

## Titles

### GET /api/titles

Paginated title browse/search over `title_basics`, left-joined to `title_ratings` when
rating filters/sorting are used. **Path parameters:** none.

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `q` | string | no | — | Free-text/prefix match on `primary_title` |
| `titleType` | string | no | — | One of `movie`, `short`, `video`, `tvseries`, `tvepisode`, `tvmini`, `tvmovie`, `tvshort`, `ttspecial`, `videogame` |
| `genre` | string | no | — | Single lowercase genre token matched against the `genres` CSV (e.g. `drama`) |
| `startYearFrom` | integer | no | — | Inclusive lower bound on `start_year` |
| `startYearTo` | integer | no | — | Inclusive upper bound on `start_year` |
| `minRating` | number | no | — | Minimum `average_rating` (0.0–10.0) |
| `minVotes` | integer | no | — | Minimum `num_votes` |
| `page` | integer | no | `0` | 0-based page |
| `size` | integer | no | `20` | Page size, max 100 |
| `sort` | string | no | `primaryTitle,asc` | Repeatable. Fields: `primaryTitle`, `startYear`, `titleType`, `runtimeMinutes`, `averageRating`, `numVotes` |

```bash
curl "http://localhost:8080/api/titles?titleType=movie&genre=drama&minRating=9.0&minVotes=100000&sort=averageRating,desc&size=2"
```

`200 OK`:

```json
{
  "content": [
    { "tconst": "tt0111161", "titleType": "movie", "primaryTitle": "The Shawshank Redemption",
      "originalTitle": "The Shawshank Redemption", "isAdult": false, "startYear": 1994,
      "endYear": null, "runtimeMinutes": 142, "genres": ["drama"],
      "averageRating": 9.3, "numVotes": 2821398 },
    { "tconst": "tt0108052", "titleType": "movie", "primaryTitle": "Schindler's List",
      "originalTitle": "Schindler's List", "isAdult": false, "startYear": 1993,
      "endYear": null, "runtimeMinutes": 195, "genres": ["biography", "drama", "history"],
      "averageRating": 9.0, "numVotes": 1400277 }
  ],
  "page": { "number": 0, "size": 2, "totalElements": 2, "totalPages": 1 }
}
```

**Errors:** `400` — `size` > 100 or < 1, `page` < 0, unknown `titleType`, `minRating`
outside 0–10, `startYearFrom` > `startYearTo`, unknown sort field/direction. `500` — database failure.

---

### GET /api/titles/{tconst}

Full detail for one title: `title_basics` row + rating + directors/writers resolved from
`title_crew` as a convenience preview.

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Title ID, e.g. `tt0111161` |

**Query parameters:** none.

```bash
curl "http://localhost:8080/api/titles/tt0111161"
```

`200 OK`:

```json
{
  "tconst": "tt0111161",
  "titleType": "movie",
  "primaryTitle": "The Shawshank Redemption",
  "originalTitle": "The Shawshank Redemption",
  "isAdult": false,
  "startYear": 1994,
  "endYear": null,
  "runtimeMinutes": 142,
  "genres": ["drama"],
  "averageRating": 9.3,
  "numVotes": 2821398,
  "directors": [ { "nconst": "nm0001104", "primaryName": "Frank Darabont" } ],
  "writers": [
    { "nconst": "nm0001104", "primaryName": "Frank Darabont" },
    { "nconst": "nm0000175", "primaryName": "Stephen King" }
  ]
}
```

**Errors:** `404` — no `title_basics` row (`"message": "Title not found: tt9999999"`).

---

### GET /api/titles/{tconst}/ratings

Rating row from `title_ratings`. Most shorts/obscure titles have no ratings row — that is a
`404`, not a zero rating.

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Title ID |

**Query parameters:** none.

```bash
curl "http://localhost:8080/api/titles/tt0903747/ratings"
```

`200 OK`:

```json
{
  "tconst": "tt0903747",
  "primaryTitle": "Breaking Bad",
  "averageRating": 9.5,
  "numVotes": 2192674
}
```

**Errors:** `404` — unknown `tconst`, or no `title_ratings` row
(`"message": "No ratings for title: tt1234567"`).

---

### GET /api/titles/{tconst}/cast

Principal cast from `title_principals` joined to `name_basics`, in `ordering` (top-billed)
order. The `characters` column (JSON-array string, e.g. `["Andy Dufresne"]`) is parsed into
a real array. The dataset caps principals at ~10 per title, so the response is a plain
array (no pagination).

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Title ID |

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `category` | string | no | `actor,actress` | Comma-separated categories to include: `actor`, `actress`, `self`, `archive_footage`, `archive_sound` |

```bash
curl "http://localhost:8080/api/titles/tt0111161/cast?category=actor,actress"
```

`200 OK`:

```json
{
  "tconst": "tt0111161",
  "primaryTitle": "The Shawshank Redemption",
  "cast": [
    { "ordering": 1, "nconst": "nm0000209", "primaryName": "Tim Robbins",
      "category": "actor", "job": null, "characters": ["Andy Dufresne"] },
    { "ordering": 2, "nconst": "nm0000151", "primaryName": "Morgan Freeman",
      "category": "actor", "job": null, "characters": ["Ellis Boyd 'Red' Redding"] },
    { "ordering": 3, "nconst": "nm0348409", "primaryName": "Bob Gunton",
      "category": "actor", "job": null, "characters": ["Warden Norton"] }
  ]
}
```

**Errors:** `404` — unknown `tconst`. `400` — unknown `category` value.

---

### GET /api/titles/{tconst}/crew

Behind-the-camera people. `directors`/`writers` come from the `title_crew` CSV columns
resolved against `name_basics`; the other groups come from `title_principals` categories
(with the `job` attribute, e.g. `"screenplay"`).

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Title ID |

**Query parameters:** none.

```bash
curl "http://localhost:8080/api/titles/tt0111161/crew"
```

`200 OK`:

```json
{
  "tconst": "tt0111161",
  "primaryTitle": "The Shawshank Redemption",
  "directors": [ { "nconst": "nm0001104", "primaryName": "Frank Darabont", "job": null } ],
  "writers": [
    { "nconst": "nm0001104", "primaryName": "Frank Darabont", "job": "screenplay" },
    { "nconst": "nm0000175", "primaryName": "Stephen King", "job": "novella" }
  ],
  "producers": [ { "nconst": "nm0553258", "primaryName": "David V. Lester", "job": "executive producer" } ],
  "composers": [ { "nconst": "nm0002353", "primaryName": "Thomas Newman", "job": null } ],
  "cinematographers": [ { "nconst": "nm0005862", "primaryName": "Roger Deakins", "job": null } ],
  "editors": [ { "nconst": "nm0290358", "primaryName": "Richard Francis-Bruce", "job": null } ]
}
```

**Errors:** `404` — unknown `tconst`.

---

### GET /api/titles/{tconst}/episodes

Paginated episodes of a series: `title_episode` rows whose `parent_tconst` matches, joined
to `title_basics` and `title_ratings`. A valid title that is not a series (or has no episode
rows) returns `200` with empty `content`.

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Parent series ID, e.g. `tt0903747` |

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `season` | integer | no | — | Restrict to one `season_number` (≥ 1); omit for all seasons |
| `page` | integer | no | `0` | 0-based page |
| `size` | integer | no | `20` | Page size, max 100 |
| `sort` | string | no | `seasonNumber,asc` | Repeatable. Fields: `seasonNumber`, `episodeNumber`, `startYear`, `primaryTitle`, `averageRating`, `numVotes` |

```bash
curl "http://localhost:8080/api/titles/tt0903747/episodes?season=1&sort=episodeNumber,asc"
```

`200 OK`:

```json
{
  "content": [
    { "tconst": "tt0959621", "primaryTitle": "Pilot", "seasonNumber": 1, "episodeNumber": 1,
      "startYear": 2008, "runtimeMinutes": 58, "averageRating": 9.0, "numVotes": 63355 },
    { "tconst": "tt1054724", "primaryTitle": "Cat's in the Bag...", "seasonNumber": 1, "episodeNumber": 2,
      "startYear": 2008, "runtimeMinutes": 48, "averageRating": 8.4, "numVotes": 51021 }
  ],
  "page": { "number": 0, "size": 20, "totalElements": 7, "totalPages": 1 }
}
```

**Errors:** `404` — unknown parent `tconst`. `400` — `season` < 1, bad pagination/sort values.

---

### GET /api/titles/{tconst}/seasons

Season overview: distinct `season_number` values from `title_episode` with episode counts.
Non-series titles return `200` with an empty list.

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Parent series ID |

**Query parameters:** none.

```bash
curl "http://localhost:8080/api/titles/tt0903747/seasons"
```

`200 OK`:

```json
{
  "tconst": "tt0903747",
  "primaryTitle": "Breaking Bad",
  "seasons": [
    { "seasonNumber": 1, "episodeCount": 7 },
    { "seasonNumber": 2, "episodeCount": 13 },
    { "seasonNumber": 3, "episodeCount": 13 },
    { "seasonNumber": 4, "episodeCount": 13 },
    { "seasonNumber": 5, "episodeCount": 16 }
  ]
}
```

**Errors:** `404` — unknown parent `tconst`.

---

### GET /api/titles/{tconst}/akas

Paginated alternate titles from `title_akas` (FK column is `title_id`), in `ordering` order.

| Path param | Type | Required | Description |
|---|---|---|---|
| `tconst` | string | yes | Title ID |

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `region` | string | no | — | Exact match on `region` (uppercase ISO 3166-1 alpha-2, e.g. `US`, `GB`, `IN`); rows with `NULL` region are excluded when set |
| `page` | integer | no | `0` | 0-based page |
| `size` | integer | no | `20` | Page size, max 100 |

```bash
curl "http://localhost:8080/api/titles/tt0111161/akas?region=GB"
```

`200 OK`:

```json
{
  "content": [
    { "ordering": 12, "title": "The Shawshank Redemption", "region": "GB", "language": null,
      "types": null, "attributes": null, "isOriginalTitle": false },
    { "ordering": 27, "title": "Rita Hayworth - The Shawshank Redemption", "region": "GB", "language": null,
      "types": "video", "attributes": "DVD title", "isOriginalTitle": false }
  ],
  "page": { "number": 0, "size": 20, "totalElements": 2, "totalPages": 1 }
}
```

**Errors:** `404` — unknown `tconst`.

---

## People

### GET /api/people

Paginated search/browse over `name_basics` (GIN full-text index on `primary_name`).
**Path parameters:** none.

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `q` | string | no | — | Free-text/prefix match on `primary_name` |
| `profession` | string | no | — | Token matched against `primary_profession` CSV (e.g. `actor`, `director`, `writer`, `producer`, `composer`, `cinematographer`, `editor`) |
| `birthYearFrom` | integer | no | — | Inclusive lower bound on `birth_year` |
| `birthYearTo` | integer | no | — | Inclusive upper bound on `birth_year` |
| `page` | integer | no | `0` | 0-based page |
| `size` | integer | no | `20` | Page size, max 100 |
| `sort` | string | no | `primaryName,asc` | Repeatable. Fields: `primaryName`, `birthYear`, `deathYear` |

```bash
curl "http://localhost:8080/api/people?q=morgan%20free&profession=actor&size=1"
```

`200 OK`:

```json
{
  "content": [
    { "nconst": "nm0000151", "primaryName": "Morgan Freeman", "birthYear": 1937, "deathYear": null,
      "primaryProfession": ["actor", "producer", "director"],
      "knownForTitles": ["tt0111161", "tt0114369", "tt0468569", "tt1028532"] }
  ],
  "page": { "number": 0, "size": 1, "totalElements": 3, "totalPages": 3 }
}
```

**Errors:** `400` — bad pagination/sort, `birthYearFrom` > `birthYearTo`.

---

### GET /api/people/{nconst}

Person detail from `name_basics` with the `known_for_titles` CSV resolved into full title
summaries (joined to `title_basics`/`title_ratings`).

| Path param | Type | Required | Description |
|---|---|---|---|
| `nconst` | string | yes | Name ID, e.g. `nm0000151` |

**Query parameters:** none.

```bash
curl "http://localhost:8080/api/people/nm0000151"
```

`200 OK`:

```json
{
  "nconst": "nm0000151",
  "primaryName": "Morgan Freeman",
  "birthYear": 1937,
  "deathYear": null,
  "primaryProfession": ["actor", "producer", "director"],
  "knownForTitles": [
    { "tconst": "tt0111161", "titleType": "movie", "primaryTitle": "The Shawshank Redemption",
      "startYear": 1994, "genres": ["drama"], "averageRating": 9.3, "numVotes": 2821398 },
    { "tconst": "tt0114369", "titleType": "movie", "primaryTitle": "Se7en",
      "startYear": 1995, "genres": ["crime", "drama", "mystery"], "averageRating": 8.6, "numVotes": 1720906 },
    { "tconst": "tt0468569", "titleType": "movie", "primaryTitle": "The Dark Knight",
      "startYear": 2008, "genres": ["action", "crime", "drama"], "averageRating": 9.0, "numVotes": 2755762 },
    { "tconst": "tt1028532", "titleType": "movie", "primaryTitle": "Hachi: A Dog's Tale",
      "startYear": 2009, "genres": ["biography", "drama", "family"], "averageRating": 8.1, "numVotes": 300000 }
  ]
}
```

**Errors:** `404` — unknown `nconst` (`"message": "Person not found: nm9999999"`).

---

### GET /api/people/{nconst}/credits

Paginated credits from `title_principals` (via `idx_title_principals_nconst`) joined to
`title_basics` and `title_ratings`.

| Path param | Type | Required | Description |
|---|---|---|---|
| `nconst` | string | yes | Name ID |

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `category` | string | no | — | Filter: `actor`, `actress`, `director`, `writer`, `producer`, `composer`, `cinematographer`, `editor`, `self`, `archive_footage`, `archive_sound` |
| `page` | integer | no | `0` | 0-based page |
| `size` | integer | no | `20` | Page size, max 100 |
| `sort` | string | no | `startYear,desc` | Repeatable. Fields: `startYear`, `primaryTitle`, `averageRating`, `numVotes`, `category` |

```bash
curl "http://localhost:8080/api/people/nm0000151/credits?category=actor&sort=startYear,desc&size=2"
```

`200 OK`:

```json
{
  "content": [
    { "tconst": "tt0111161", "titleType": "movie", "primaryTitle": "The Shawshank Redemption",
      "startYear": 1994, "category": "actor", "job": null,
      "characters": ["Ellis Boyd 'Red' Redding"], "averageRating": 9.3, "numVotes": 2821398 },
    { "tconst": "tt0114369", "titleType": "movie", "primaryTitle": "Se7en",
      "startYear": 1995, "category": "actor", "job": null,
      "characters": ["Detective Lt. William Somerset"], "averageRating": 8.6, "numVotes": 1720906 }
  ],
  "page": { "number": 0, "size": 2, "totalElements": 148, "totalPages": 74 }
}
```

**Errors:** `404` — unknown `nconst`. `400` — unknown `category`, bad pagination/sort.

---

## Genres

### GET /api/genres

Distinct genre tokens with title counts. `genres` is stored as a lowercase CSV on
`title_basics`; the backend splits/aggregates it. Not paginated — the vocabulary is small
(~28 tokens). **Path parameters:** none.

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `titleType` | string | no | — | Count only titles of this type (e.g. `movie`) |
| `sort` | string | no | `titleCount,desc` | Fields: `genre`, `titleCount` |

```bash
curl "http://localhost:8080/api/genres?titleType=movie"
```

`200 OK`:

```json
{
  "titleType": "movie",
  "genres": [
    { "genre": "drama", "titleCount": 132841 },
    { "genre": "comedy", "titleCount": 96512 },
    { "genre": "horror", "titleCount": 45890 },
    { "genre": "romance", "titleCount": 34721 },
    { "genre": "action", "titleCount": 27654 },
    { "genre": "sci-fi", "titleCount": 12003 }
  ]
}
```

**Errors:** `400` — unknown `titleType` or sort field.

---

## Search

### GET /api/search

Combined quick-search: top-N matching **titles** (by `primary_title`) and **people** (by
`primary_name`) in one call, for the frontend search box/autocomplete. Each list is ranked
by relevance, then rating (titles) or name (people). Not paginated; bounded by `limit`.
**Path parameters:** none.

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `q` | string | yes | — | Search text, ≥ 1 char after trim. Missing/blank → `400` |
| `limit` | integer | no | `5` | Max results **per type**, 1–20 |

```bash
curl "http://localhost:8080/api/search?q=breaking%20bad&limit=2"
```

`200 OK`:

```json
{
  "q": "breaking bad",
  "titles": [
    { "tconst": "tt0903747", "titleType": "tvseries", "primaryTitle": "Breaking Bad",
      "startYear": 2008, "endYear": 2013, "genres": ["crime", "drama", "thriller"],
      "averageRating": 9.5, "numVotes": 2192674 },
    { "tconst": "tt5580390", "titleType": "tvseries", "primaryTitle": "Talking Bad",
      "startYear": 2013, "endYear": 2013, "genres": ["talk-show"],
      "averageRating": 7.8, "numVotes": 5121 }
  ],
  "people": [
    { "nconst": "nm0186505", "primaryName": "Bryan Cranston", "birthYear": 1956,
      "primaryProfession": ["actor", "producer", "director"] },
    { "nconst": "nm0666739", "primaryName": "Aaron Paul", "birthYear": 1979,
      "primaryProfession": ["actor", "producer"] }
  ]
}
```

**Errors:** `400` — `q` missing/blank (`"message": "Query parameter 'q' is required"`),
`limit` outside 1–20.

---

## Stats

### GET /api/stats/top-rated

Top-rated titles from `title_ratings` joined to `title_basics`, guarded by a minimum-vote
threshold (uses `idx_title_ratings_avg_rating` / `idx_title_ratings_num_votes`).
**Path parameters:** none.

| Param | Type | Required | Default | Description |
|---|---|---|---|---|
| `titleType` | string | no | `movie` | Restrict to one title type |
| `genre` | string | no | — | Single lowercase genre token |
| `minVotes` | integer | no | `10000` | Minimum `num_votes`, ≥ 0 |
| `limit` | integer | no | `10` | Results to return, 1–50 |

```bash
curl "http://localhost:8080/api/stats/top-rated?titleType=tvseries&genre=crime&minVotes=100000&limit=2"
```

`200 OK`:

```json
{
  "titleType": "tvseries",
  "genre": "crime",
  "minVotes": 100000,
  "results": [
    { "rank": 1, "tconst": "tt0903747", "primaryTitle": "Breaking Bad", "titleType": "tvseries",
      "startYear": 2008, "genres": ["crime", "drama", "thriller"],
      "averageRating": 9.5, "numVotes": 2192674 },
    { "rank": 2, "tconst": "tt0417299", "primaryTitle": "The Sopranos", "titleType": "tvseries",
      "startYear": 1999, "genres": ["crime", "drama"],
      "averageRating": 9.2, "numVotes": 391245 }
  ]
}
```

**Errors:** `400` — `limit` outside 1–50, negative `minVotes`, unknown `titleType`.

---

### GET /api/stats/summary

Catalog-wide aggregate counts for the dashboard/home page.
**Path parameters:** none. **Query parameters:** none.

```bash
curl "http://localhost:8080/api/stats/summary"
```

`200 OK`:

```json
{
  "totalTitles": 10238456,
  "titlesByType": {
    "movie": 412768, "short": 654321, "video": 190455, "tvseries": 261409,
    "tvepisode": 7458231, "tvmini": 45123, "tvmovie": 148902, "tvshort": 25481,
    "ttspecial": 96543, "videogame": 34180
  },
  "totalPeople": 13026541,
  "ratedTitles": 1520873,
  "totalEpisodes": 7458231
}
```

**Errors:** `500` — aggregate query failure (e.g. dataset still loading).

---

## Appendix: Coded Values

Filters use the raw dataset vocabularies (full data dictionary in [`MODELS.md`](./MODELS.md)):

- **`titleType`**: `movie`, `short`, `video`, `tvseries`, `tvepisode`, `tvmini`, `tvmovie`, `tvshort`, `ttspecial`, `videogame`
- **principal `category`**: `actor`, `actress`, `director`, `writer`, `producer`, `composer`, `cinematographer`, `editor`, `self`, `archive_footage`, `archive_sound`
- **`genre` tokens** (lowercase): `action`, `adult`, `adventure`, `animation`, `biography`, `comedy`, `crime`, `documentary`, `drama`, `family`, `fantasy`, `film-noir`, `game-show`, `history`, `horror`, `music`, `musical`, `mystery`, `news`, `reality-tv`, `romance`, `sci-fi`, `short`, `sport`, `talk-show`, `thriller`, `war`, `western`
- **`region`**: uppercase ISO 3166-1 alpha-2 (`US`, `GB`, `IN`, `JP`, …)
