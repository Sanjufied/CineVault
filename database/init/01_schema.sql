-- CineVault schema for the IMDb Non-Commercial Datasets.
-- Tables mirror the public TSV files available at datasets.imdbws.com.

CREATE TABLE IF NOT EXISTS title_basics (
    tconst          VARCHAR(20) PRIMARY KEY,
    title_type      VARCHAR(50),
    primary_title   TEXT,
    original_title  TEXT,
    is_adult        INTEGER CHECK (is_adult IN (0, 1)),
    start_year      INTEGER,
    end_year        INTEGER,
    runtime_minutes INTEGER,
    genres          TEXT
);

CREATE INDEX IF NOT EXISTS idx_title_basics_title_type ON title_basics(title_type);
CREATE INDEX IF NOT EXISTS idx_title_basics_start_year ON title_basics(start_year);
CREATE INDEX IF NOT EXISTS idx_title_basics_genres ON title_basics USING gin(to_tsvector('english', COALESCE(genres, '')));

CREATE TABLE IF NOT EXISTS title_ratings (
    tconst          VARCHAR(20) PRIMARY KEY REFERENCES title_basics(tconst),
    average_rating  NUMERIC(3,1),
    num_votes       INTEGER
);

CREATE INDEX IF NOT EXISTS idx_title_ratings_avg_rating ON title_ratings(average_rating);
CREATE INDEX IF NOT EXISTS idx_title_ratings_num_votes ON title_ratings(num_votes);

CREATE TABLE IF NOT EXISTS title_akas (
    title_id            VARCHAR(20) NOT NULL REFERENCES title_basics(tconst),
    ordering            INTEGER NOT NULL,
    title               TEXT,
    region              VARCHAR(10),
    language            VARCHAR(10),
    types               TEXT,
    attributes          TEXT,
    is_original_title   INTEGER CHECK (is_original_title IN (0, 1)),
    PRIMARY KEY (title_id, ordering)
);

CREATE INDEX IF NOT EXISTS idx_title_akas_region ON title_akas(region);

CREATE TABLE IF NOT EXISTS title_crew (
    tconst      VARCHAR(20) PRIMARY KEY REFERENCES title_basics(tconst),
    directors   TEXT,
    writers     TEXT
);

CREATE TABLE IF NOT EXISTS title_episode (
    tconst          VARCHAR(20) PRIMARY KEY REFERENCES title_basics(tconst),
    parent_tconst   VARCHAR(20) REFERENCES title_basics(tconst),
    season_number   INTEGER,
    episode_number  INTEGER
);

CREATE INDEX IF NOT EXISTS idx_title_episode_parent ON title_episode(parent_tconst);

CREATE TABLE IF NOT EXISTS title_principals (
    tconst      VARCHAR(20) NOT NULL REFERENCES title_basics(tconst),
    ordering    INTEGER NOT NULL,
    nconst      VARCHAR(20) NOT NULL,
    category    VARCHAR(100),
    job         TEXT,
    characters  TEXT,
    PRIMARY KEY (tconst, ordering)
);

CREATE INDEX IF NOT EXISTS idx_title_principals_nconst ON title_principals(nconst);

CREATE TABLE IF NOT EXISTS name_basics (
    nconst              VARCHAR(20) PRIMARY KEY,
    primary_name        TEXT,
    birth_year          INTEGER,
    death_year          INTEGER,
    primary_profession  TEXT,
    known_for_titles    TEXT
);

CREATE INDEX IF NOT EXISTS idx_name_basics_primary_name ON name_basics USING gin(to_tsvector('english', COALESCE(primary_name, '')));
