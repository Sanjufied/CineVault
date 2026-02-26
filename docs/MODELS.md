# CineVault Data Models

> **Status: Expected documentation.** Derived from the migration scripts found in `database/` (`init/01_schema.sql`); reconcile once backend entities and data loading land.

## Overview

- **Dataset:** IMDb Non-Commercial Datasets — `.tsv.gz` dumps from
  [datasets.imdbws.com](https://datasets.imdbws.com), COPY-loaded into PostgreSQL 16
  (DB `cinevault`, container port `5432`, host port `5434`).
- **Scale:** 10.2M+ titles, ~13M names, ~58.9M principal credits.
- **Tables:** 7 — `title_basics`, `title_ratings`, `title_akas`, `title_crew`,
  `title_episode`, `title_principals`, `name_basics`. Each mirrors one public TSV file.
- **TSV loading conventions:** the literal `\N` becomes SQL `NULL`; `is_adult` and
  `is_original_title` load as `INTEGER` `0/1`; list-valued fields (`genres`,
  `primary_profession`, `known_for_titles`, `directors`, `writers`) load as raw
  comma-separated `TEXT` and are split by the API layer.

### Schema as migrated — notes

The migration script in `database/init/01_schema.sql` is authoritative. Points worth
flagging for the backend implementation:

| Aspect | Actual schema | Consequence |
|---|---|---|
| ID columns | `VARCHAR(20)` (not `CHAR(9)`) | No blank-padding; IDs compare/trim naturally |
| `title_akas.title_id` | named `title_id` (not IMDb's `titleid`) | Entity/DTO mapping must use `title_id` |
| Booleans | `is_adult`, `is_original_title` are `INTEGER CHECK (... IN (0, 1))` | Map to Java `Integer` or a converter; API exposes booleans |
| Nullability | `title_type`, `primary_title` have no `NOT NULL` | Tolerate `null` titles/types defensively |
| `title_principals.nconst` | `NOT NULL` but **no FK** to `name_basics` | Logical join only; orphan credits are possible |
| `title_principals`/`title_akas` FKs | reference `title_basics(tconst)` | Load order: `title_basics` → `name_basics` → dependent tables |

### Entity-relationship diagram

```mermaid
erDiagram
    title_basics ||--o| title_ratings : "tconst (PK = PK/FK)"
    title_basics ||--o{ title_akas : "title_id -> tconst"
    title_basics ||--o| title_crew : "tconst (PK = PK/FK)"
    title_basics ||--o| title_episode : "tconst (episode PK/FK)"
    title_basics ||--o{ title_episode : "parent_tconst -> tconst (series)"
    title_basics ||--o{ title_principals : "tconst -> tconst"
    name_basics ||--o{ title_principals : "nconst (logical, no DB FK)"

    title_basics {
        VARCHAR(20) tconst PK
        VARCHAR(50) title_type
        TEXT primary_title
        TEXT original_title
        INTEGER is_adult "CHECK 0/1"
        INTEGER start_year
        INTEGER end_year
        INTEGER runtime_minutes
        TEXT genres "csv"
    }
    title_ratings {
        VARCHAR(20) tconst PK,FK
        NUMERIC average_rating "3_1 precision"
        INTEGER num_votes
    }
    title_akas {
        VARCHAR(20) title_id PK,FK
        INTEGER ordering PK
        TEXT title
        VARCHAR(10) region
        VARCHAR(10) language
        TEXT types
        TEXT attributes
        INTEGER is_original_title "CHECK 0/1"
    }
    title_crew {
        VARCHAR(20) tconst PK,FK
        TEXT directors "csv of nconst"
        TEXT writers "csv of nconst"
    }
    title_episode {
        VARCHAR(20) tconst PK,FK
        VARCHAR(20) parent_tconst FK
        INTEGER season_number
        INTEGER episode_number
    }
    title_principals {
        VARCHAR(20) tconst PK,FK
        INTEGER ordering PK
        VARCHAR(20) nconst "logical ref, no FK"
        VARCHAR(100) category
        TEXT job
        TEXT characters "JSON-array string"
    }
    name_basics {
        VARCHAR(20) nconst PK
        TEXT primary_name
        INTEGER birth_year
        INTEGER death_year
        TEXT primary_profession "csv, max 3"
        TEXT known_for_titles "csv, max 4"
    }
```

---

## title_basics

**Purpose:** core facts for every title (one row per TSV row of `title.basics.tsv.gz`).
The hub table all other title tables reference.

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `tconst` | `VARCHAR(20)` | no | PK | Title ID, `tt` + digits, e.g. `tt0111161` |
| `title_type` | `VARCHAR(50)` | yes | indexed | Format of the title (see data dictionary) |
| `primary_title` | `TEXT` | yes | — | Canonical display title |
| `original_title` | `TEXT` | yes | — | Original/original-language title |
| `is_adult` | `INTEGER` | yes | `CHECK (is_adult IN (0, 1))` | `0` = non-adult, `1` = adult |
| `start_year` | `INTEGER` | yes | indexed | First release year (series: premiere year) |
| `end_year` | `INTEGER` | yes | — | Series end year; `NULL` for movies/ongoing series |
| `runtime_minutes` | `INTEGER` | yes | — | Runtime in minutes |
| `genres` | `TEXT` | yes | GIN (full-text) | Lowercase genre tokens, CSV, e.g. `drama,crime` |

**Relationships:** referenced by `title_ratings.tconst`, `title_akas.title_id`,
`title_crew.tconst`, `title_episode.tconst` and `title_episode.parent_tconst`, and
`title_principals.tconst`. `genres`/`known_for_titles`-style CSVs are resolved in the API,
not the DB.

**Indexes (existing):** `idx_title_basics_title_type (title_type)`,
`idx_title_basics_start_year (start_year)`,
`idx_title_basics_genres GIN (to_tsvector('english', COALESCE(genres, '')))`.

**Suggested additions for API queries:**

- `CREATE EXTENSION pg_trgm;` + `GIN (primary_title gin_trgm_ops)` — powers `q` prefix/substring
  search on `GET /api/titles` and `GET /api/search` (the current GIN full-text index on `genres`
  does not index titles).
- `(title_type, start_year)` composite — the common browse filter combination.

**Suggested Spring mapping:** entity `TitleBasic` (`@Table(name = "title_basics")`,
`@Id String tconst`); response DTOs `TitleSummaryDto`, `TitleDetailDto` (splits `genres`
CSV → `List<String>`, maps `is_adult` → `boolean isAdult`).

---

## title_ratings

**Purpose:** IMDb rating aggregate per title (`title.ratings.tsv.gz`). 1:0..1 with
`title_basics` — most titles have no row.

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `tconst` | `VARCHAR(20)` | no | PK, FK → `title_basics(tconst)` | Title ID |
| `average_rating` | `NUMERIC(3,1)` | yes | indexed | Weighted average, 0.0–10.0 |
| `num_votes` | `INTEGER` | yes | indexed | Total votes |

**Relationships:** one row per rated title; joined to `title_basics` for list/search
endpoints (`minRating`, `minVotes`, `sort=averageRating`).

**Indexes (existing):** `idx_title_ratings_avg_rating (average_rating)`,
`idx_title_ratings_num_votes (num_votes)`.

**Suggested additions:** composite `(average_rating DESC, num_votes DESC)` — matches
`GET /api/stats/top-rated` (order by rating with a vote floor) in a single scan.

**Suggested Spring mapping:** entity `TitleRating`; DTO `RatingsDto`
(`tconst`, `averageRating` as `BigDecimal`/`Double`, `numVotes`). Consider embedding
rating fields into `TitleSummaryDto` via a left join projection.

---

## title_akas

**Purpose:** alternate/regional titles (`title.akas.tsv.gz`). Note the migrated column is
`title_id` (not IMDb's `titleid`).

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `title_id` | `VARCHAR(20)` | no | PK (composite), FK → `title_basics(tconst)` | Title ID |
| `ordering` | `INTEGER` | no | PK (composite) | AKA sequence number within the title |
| `title` | `TEXT` | yes | — | The alternate title text |
| `region` | `VARCHAR(10)` | yes | indexed | Uppercase ISO 3166-1 alpha-2 region, `NULL` if unknown |
| `language` | `VARCHAR(10)` | yes | — | Language of the AKA title |
| `types` | `TEXT` | yes | — | AKA type, e.g. `imdbDisplay`, `video`, `tv`, `festival` |
| `attributes` | `TEXT` | yes | — | Free-text detail, e.g. `DVD title`, `literal title` |
| `is_original_title` | `INTEGER` | yes | `CHECK (is_original_title IN (0, 1))` | `1` = this is the original title |

**Relationships:** N rows per `title_basics` row; PK `(title_id, ordering)`.

**Indexes (existing):** `idx_title_akas_region (region)`.

**Suggested additions:** `(title_id, region)` composite — serves
`GET /api/titles/{tconst}/akas?region=GB` without scanning all AKAs of popular titles
(the PK prefix `title_id` already helps; the composite makes the filter index-only).

**Suggested Spring mapping:** entity `TitleAka` (field `titleId`, not `titleid`);
DTO `AkaDto` with `isOriginalTitle` as `boolean`.

---

## title_crew

**Purpose:** director/writer shorthand per title (`title.crew.tsv.gz`). 1:0..1 with
`title_basics`. A condensed complement to `title_principals` (which also carries
`director`/`writer` categories for top-billed crew).

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `tconst` | `VARCHAR(20)` | no | PK, FK → `title_basics(tconst)` | Title ID |
| `directors` | `TEXT` | yes | — | CSV of `nconst` values, `NULL` when none |
| `writers` | `TEXT` | yes | — | CSV of `nconst` values, `NULL` when none |

**Relationships:** `directors`/`writers` CSVs are *logical* references to
`name_basics.nconst` — no FKs exist; resolve by splitting and joining in queries
(`GET /api/titles/{tconst}`, `GET /api/titles/{tconst}/crew`).

**Indexes:** PK on `tconst` is sufficient (always looked up by title).

**Suggested Spring mapping:** entity `TitleCrew`; DTOs resolve IDs to
`PersonRefDto { nconst, primaryName, job }` lists inside `TitleDetailDto`/`CrewDto`.

---

## title_episode

**Purpose:** episode → series mapping (`title.episode.tsv.gz`). Self-referencing usage of
`title_basics`: the row's own `tconst` is the episode (also present in `title_basics` as
`tvepisode`), `parent_tconst` is the series.

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `tconst` | `VARCHAR(20)` | no | PK, FK → `title_basics(tconst)` | Episode's title ID |
| `parent_tconst` | `VARCHAR(20)` | yes | FK → `title_basics(tconst)`, indexed | Series' title ID |
| `season_number` | `INTEGER` | yes | — | Season; `NULL` when unknown |
| `episode_number` | `INTEGER` | yes | — | Episode within season; `NULL` when unknown |

**Relationships:** each episode row joins back to `title_basics` twice (own metadata and
parent series); joined to `title_ratings` for per-episode ratings.

**Indexes (existing):** `idx_title_episode_parent (parent_tconst)`.

**Suggested additions:** `(parent_tconst, season_number, episode_number)` composite —
directly supports `GET /api/titles/{tconst}/episodes?season=N` ordering and
`GET /api/titles/{tconst}/seasons` (`GROUP BY season_number`) as index-only operations.

**Suggested Spring mapping:** entity `TitleEpisode`; DTOs `EpisodeDto` (joined title +
rating fields) and `SeasonDto { seasonNumber, episodeCount }`.

---

## title_principals

**Purpose:** top-billed/primary credits per title (`title.principals.tsv.gz`, ~58.9M rows —
the largest table). One row per (title, person, role-slot).

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `tconst` | `VARCHAR(20)` | no | PK (composite), FK → `title_basics(tconst)` | Title ID |
| `ordering` | `INTEGER` | no | PK (composite) | Billing/position within the title's credits |
| `nconst` | `VARCHAR(20)` | no | indexed; **no FK** (logical ref to `name_basics.nconst`) | Person ID |
| `category` | `VARCHAR(100)` | yes | — | Role type (see data dictionary) |
| `job` | `TEXT` | yes | — | Specific job attribute, e.g. `executive producer`, `screenplay` |
| `characters` | `TEXT` | yes | — | JSON-array string of character names, e.g. `["Andy Dufresne"]`; parse in the API layer |

**Relationships:** N credits per title; N credits per person. The person side is a logical
relationship only — the migration declares no FK on `nconst`, so joins to `name_basics`
must tolerate missing rows (e.g. use `LEFT JOIN`).

**Indexes (existing):** PK `(tconst, ordering)` serves title-side lookups in billing order;
`idx_title_principals_nconst (nconst)` serves person-side lookups.

**Suggested additions:**

- `(nconst, category)` composite — `GET /api/people/{nconst}/credits?category=actor`
  filters within one person's (potentially hundreds of) credits.
- `(tconst, category)` composite — `GET /api/titles/{tconst}/cast?category=...` and crew
  category extraction (PK prefix helps, but category filtering over popular titles benefits).

**Suggested Spring mapping:** entity `TitlePrincipal`; DTOs `CastMemberDto`
(`characters` parsed to `List<String>`) and `CreditDto` (joined with title + rating fields).
Given the row count, prefer interface-based projections / native queries over full entity loads.

---

## name_basics

**Purpose:** one row per person (`name.basics.tsv.gz`, ~13M rows).

| Column | Type | Nullable | Keys/Constraints | Description |
|---|---|---|---|---|
| `nconst` | `VARCHAR(20)` | no | PK | Person ID, `nm` + digits, e.g. `nm0000151` |
| `primary_name` | `TEXT` | yes | GIN (full-text) | Display name |
| `birth_year` | `INTEGER` | yes | — | Year of birth; `NULL` if unknown |
| `death_year` | `INTEGER` | yes | — | Year of death; `NULL` if living/unknown |
| `primary_profession` | `TEXT` | yes | — | Up to 3 profession tokens, CSV (e.g. `actor,producer`) |
| `known_for_titles` | `TEXT` | yes | — | Up to 4 `tconst` values, CSV — logical refs to `title_basics` |

**Relationships:** logically referenced by `title_principals.nconst` (no DB FK) and by
`name_basics.known_for_titles` / `title_crew.directors|writers` CSVs. Resolution happens
in queries/DTO assembly (`GET /api/people/{nconst}` returns `knownForTitles` as full
`TitleSummaryDto` objects).

**Indexes (existing):** `idx_name_basics_primary_name GIN (to_tsvector('english', COALESCE(primary_name, '')))`.

**Suggested additions:**

- `pg_trgm` GIN on `primary_name` — autocomplete/prefix search (`GET /api/search`,
  `q=morgan free`) matches partial tokens better than word-based `to_tsvector`.
- `(birth_year)` B-tree — `birthYearFrom`/`birthYearTo` range filters on `GET /api/people`.

**Suggested Spring mapping:** entity `NameBasic`; DTOs `PersonSummaryDto` and
`PersonDetailDto` (splits `primary_profession` → `List<String>`, resolves
`known_for_titles` → `List<TitleSummaryDto>`).

---

## Data Dictionary

### title_type (title_basics.title_type)

| Value | Meaning |
|---|---|
| `movie` | Feature film |
| `short` | Short film |
| `video` | Direct-to-video release |
| `tvseries` | TV series (has episodes via `title_episode`) |
| `tvepisode` | TV episode (child of a `tvseries`/`tvmini`) |
| `tvmini` | TV mini-series |
| `tvmovie` | TV movie |
| `tvshort` | TV short |
| `ttspecial` | TV special |
| `videogame` | Video game title |

### principal category (title_principals.category)

| Value | Meaning |
|---|---|
| `actor` | Male-identifying or unspecified cast |
| `actress` | Female-identifying cast |
| `director` | Director credit |
| `writer` | Writer credit |
| `producer` | Producer credit (specifics in `job`) |
| `composer` | Music composer |
| `cinematographer` | Director of photography |
| `editor` | Film/video editor |
| `self` | Appears as themselves |
| `archive_footage` | Appears via archive footage |
| `archive_sound` | Appears via archive audio |

### genre tokens (title_basics.genres, CSV)

Lowercase, comma-separated, up to 3 per title:
`action`, `adult`, `adventure`, `animation`, `biography`, `comedy`, `crime`,
`documentary`, `drama`, `family`, `fantasy`, `film-noir`, `game-show`, `history`,
`horror`, `music`, `musical`, `mystery`, `news`, `reality-tv`, `romance`, `sci-fi`,
`short`, `sport`, `talk-show`, `thriller`, `war`, `western`.

### Boolean-as-integer flags

| Column | `0` | `1` | API JSON |
|---|---|---|---|
| `title_basics.is_adult` | non-adult content | adult content | `isAdult: false/true` |
| `title_akas.is_original_title` | not the original title | is the original title | `isOriginalTitle: false/true` |

Both carry `CHECK (col IN (0, 1))`; `NULL` is tolerated and surfaces as `false` in DTOs.

### Other coded/free-form columns

| Column | Values | Notes |
|---|---|---|
| `title_akas.region` | uppercase ISO 3166-1 alpha-2 (`US`, `GB`, `IN`, …) | `NULL` when unknown |
| `title_akas.types` | `imdbDisplay`, `original`, `video`, `tv`, `festival`, `dvd`, … | IMDb-defined AKA type |
| `title_principals.characters` | JSON-array string, e.g. `["Andy Dufresne"]` | Parse before serializing to API responses |
| `name_basics.primary_profession` | profession tokens (same vocabulary as categories, plus e.g. `soundtrack`, `art_department`) | Max 3, CSV |
| `title_crew.directors` / `writers` | CSV of `nconst` (`nm0001104,nm0000175`) | Logical refs to `name_basics` |

### Load order (COPY dependencies)

1. `title_basics`, `name_basics` (no dependencies)
2. `title_ratings`, `title_crew`, `title_akas`, `title_principals` (FK → `title_basics`;
   principals has no FK on `nconst`, so it can load after step 1)
3. `title_episode` (FKs → `title_basics` twice: `tconst` and `parent_tconst`)

See [`API.md`](./API.md) for the REST contract served over these tables.
