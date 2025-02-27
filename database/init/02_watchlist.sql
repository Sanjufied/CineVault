-- Application table. IMDb dataset tables are created by 01_schema.sql and are not altered here.

CREATE TABLE IF NOT EXISTS user_watchlist (
    id           BIGSERIAL PRIMARY KEY,
    user_id      VARCHAR(64) NOT NULL,
    tconst       VARCHAR(20) NOT NULL REFERENCES title_basics(tconst),
    status       VARCHAR(32) NOT NULL,
    user_rating  INTEGER,
    added_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_watchlist_user_title UNIQUE (user_id, tconst),
    CONSTRAINT ck_user_watchlist_status CHECK (status IN ('WANT_TO_WATCH', 'WATCHING', 'COMPLETED')),
    CONSTRAINT ck_user_watchlist_rating CHECK (user_rating IS NULL OR user_rating BETWEEN 1 AND 10)
);

CREATE INDEX IF NOT EXISTS idx_user_watchlist_user_id ON user_watchlist (user_id);
