# CineVault — Movie & TV Catalog (IMDb Clone)

## 1. Project Overview
**CineVault** is a high-scale film, television, and cast discovery catalog powered by the official IMDb Non-Commercial Datasets. It focuses on complex relational searches across tens of millions of titles, cast credits, and weighted audience ratings, paired with user watchlists and personal reviews.

- **Frontend Stack:** React (styled using the `Runway` design system from `awesome-design-md`)
- **Backend Stack:** Java 21+, Spring Boot 3.x, Spring Data JPA / JDBC, PostgreSQL
- **Database Source:** IMDb Non-Commercial Datasets (`title.basics`, `title.ratings`, `title.principals`, `name.basics`, `title.episode`)

---

## 2. Database Schema & Scale
Your PostgreSQL instance will host normalized tables imported via Postgres `COPY`:
- `titles` (`tconst` PK, `title_type`, `primary_title`, `original_title`, `is_adult`, `start_year`, `end_year`, `runtime_minutes`, `genres`) — ~10.2M rows
- `ratings` (`tconst` PK/FK, `average_rating`, `num_votes`) — ~1.4M rows
- `people` (`nconst` PK, `primary_name`, `birth_year`, `death_year`, `primary_profession`, `known_for_titles`) — ~13M rows
- `principals` (`tconst`, `ordering`, `nconst`, `category`, `job`, `characters`) — ~58.9M rows
- `episodes` (`tconst` PK/FK, `parent_tconst`, `season_number`, `episode_number`)
- `user_watchlist` *(app table)* (`id`, `user_id`, `tconst`, `status`, `user_rating`, `added_at`)

---

## 3. Backend Learning Objectives (Spring Boot)
1. **Full-Text Search & GIN Indexing:** Searching 10.2M movie/TV titles cleanly using PostgreSQL `tsvector` / `pg_trgm` trigram indexes instead of slow `LIKE '%query%'` scans.
2. **Dynamic Query Building (`Specification` / Criteria API):** Combining optional filters (`genre`, `titleType`, `minRating`, `minVotes`, `releaseYearFrom`, `releaseYearTo`) cleanly in Spring Data.
3. **Many-to-Many Join Optimization:** Efficiently fetching top-billed cast and crew from a 58.9M-row `principals` table sorted by `ordering`.
4. **Caching Hot Endpoints:** Using `@Cacheable` (Caffeine or Redis) on top-rated charts and genre aggregations.

---

## 4. Functional Scope & Milestones

### Milestone 1: Catalog Browsing & Charts
- `GET /api/v1/titles/search` — Search and filter titles by keyword, `titleType` (`movie`, `tvSeries`, `short`), `genre`, `minRating`, and `year`.
- `GET /api/v1/titles/top-rated` — Retrieve top-rated movies or TV shows with a minimum vote threshold (`minVotes=10000`).
- `GET /api/v1/titles/{tconst}` — Full title metadata, rating stats, and top 15 cast/crew members with character names.

### Milestone 2: Cast, Crew & Series Episodes
- `GET /api/v1/people/{nconst}` — Actor/director bio, profession tags, and filmography sorted by rating or release year.
- `GET /api/v1/titles/{tconst}/seasons/{seasonNumber}` — Fetch all episodes for a TV series season ordered by `episode_number`.

### Milestone 3: User Watchlists & Ratings (Write Operations)
- `GET /api/v1/users/{userId}/watchlist` — Retrieve user's saved titles filtered by status (`WANT_TO_WATCH`, `WATCHING`, `COMPLETED`).
- `POST /api/v1/users/{userId}/watchlist` — Add a title (`tconst`) to a user's watchlist (upsert/idempotent behavior).
- `PATCH /api/v1/users/{userId}/watchlist/{tconst}` — Update watch status or submit a 1–10 personal user score.
- `DELETE /api/v1/users/{userId}/watchlist/{tconst}` — Remove a title from the watchlist.

---

## 5. Non-Functional Requirements
- **Adult Content Guardrail:** Exclude `is_adult = true` by default unless explicitly requested.
- **Pagination:** All list/search endpoints must cap `size <= 50` to protect JVM heap.