INSERT INTO title_basics (
    tconst, title_type, primary_title, original_title, is_adult, start_year, end_year, runtime_minutes, genres
) VALUES
    ('tt0111161', 'movie', 'The Shawshank Redemption', 'The Shawshank Redemption', 0, 1994, NULL, 142, 'drama'),
    ('tt0468569', 'movie', 'The Dark Knight', 'The Dark Knight', 0, 2008, NULL, 152, 'action,crime,drama'),
    ('tt1375666', 'movie', 'Inception', 'Inception', 0, 2010, NULL, 148, 'action,adventure,sci-fi'),
    ('tt0816692', 'movie', 'Interstellar', 'Interstellar', 0, 2014, NULL, 169, 'adventure,drama,sci-fi'),
    ('tt0903747', 'tvseries', 'Breaking Bad', 'Breaking Bad', 0, 2008, 2013, 49, 'crime,drama,thriller'),
    ('tt0185906', 'tvmini', 'Band of Brothers', 'Band of Brothers', 0, 2001, 2001, 594, 'drama,history,war'),
    ('tt0000001', 'short', 'The Silent Short', 'The Silent Short', 0, 2015, NULL, 12, 'documentary'),
    ('tt0000002', 'movie', 'Low Vote Gem', 'Low Vote Gem', 0, 2020, NULL, 100, 'comedy'),
    ('tt0000003', 'movie', 'Adult Exclusive', 'Adult Exclusive', 1, 1999, NULL, 90, 'adult'),
    ('tt0000004', 'movie', 'Unrated Story', 'Unrated Story', 0, 2021, NULL, 95, 'drama'),
    ('tt0000005', 'movie', 'Ensemble Piece', 'Ensemble Piece', 0, 2012, NULL, 120, 'comedy'),
    ('tt0000007', 'movie', 'Inception Protocol', 'Inception Protocol', 0, 2011, NULL, 110, 'action'),
    ('tt0959621', 'tvepisode', 'Pilot', 'Pilot', 0, 2008, NULL, 58, 'crime,drama,thriller'),
    ('tt1054724', 'tvepisode', 'Cat''s in the Bag...', 'Cat''s in the Bag...', 0, 2008, NULL, 48, 'crime,drama'),
    ('tt0000010', 'tvepisode', 'Seven Thirty-Seven', 'Seven Thirty-Seven', 0, 2009, NULL, 47, 'crime,drama,thriller');

INSERT INTO title_ratings (tconst, average_rating, num_votes) VALUES
    ('tt0111161', 9.3, 2821398),
    ('tt0468569', 9.0, 2755762),
    ('tt1375666', 8.8, 2589120),
    ('tt0816692', 8.7, 2100000),
    ('tt0903747', 9.5, 2192674),
    ('tt0185906', 9.4, 500000),
    ('tt0000001', 7.2, 800),
    ('tt0000002', 9.9, 12),
    ('tt0000003', 9.9, 100000),
    ('tt0000005', 6.0, 4000),
    ('tt0000007', 6.5, 1500),
    ('tt0959621', 9.1, 40000),
    ('tt1054724', 8.6, 30000),
    ('tt0000010', 8.7, 25000);

INSERT INTO name_basics (
    nconst, primary_name, birth_year, death_year, primary_profession, known_for_titles
) VALUES
    ('nm0000138', 'Leonardo DiCaprio', 1974, NULL, 'actor,producer', 'tt1375666'),
    ('nm0634240', 'Christopher Nolan', 1970, NULL, 'writer,director,producer', 'tt1375666,tt0468569'),
    ('nm0000209', 'Tim Robbins', 1958, NULL, 'actor,director', 'tt0111161'),
    ('nm0000151', 'Morgan Freeman', 1937, NULL, 'actor,producer,director', 'tt0111161'),
    ('nm0186505', 'Bryan Cranston', 1956, NULL, 'actor,producer,director', 'tt0903747');

INSERT INTO name_basics (
    nconst, primary_name, birth_year, death_year, primary_profession, known_for_titles
)
SELECT
    'nm900' || lpad(CAST(i AS text), 4, '0'),
    'Cast Member ' || lpad(CAST(i AS text), 2, '0'),
    NULL,
    NULL,
    'actor',
    'tt0000005'
FROM generate_series(1, 16) AS i;

INSERT INTO title_principals (tconst, ordering, nconst, category, job, characters) VALUES
    ('tt1375666', 1, 'nm0000138', 'actor', NULL, '["Cobb"]'),
    ('tt1375666', 3, 'nm0634240', 'writer', 'screenplay', NULL),
    ('tt1375666', 4, 'nm0634240', 'director', NULL, NULL),
    ('tt0468569', 1, 'nm0634240', 'director', NULL, NULL),
    ('tt0111161', 1, 'nm0000209', 'actor', NULL, '["Andy Dufresne"]'),
    ('tt0111161', 2, 'nm0000151', 'actor', NULL, '["Ellis Boyd ''Red'' Redding"]'),
    ('tt0903747', 1, 'nm0186505', 'actor', NULL, '["Walter White"]');

INSERT INTO title_principals (tconst, ordering, nconst, category, job, characters)
SELECT
    'tt0000005',
    i,
    'nm900' || lpad(CAST(i AS text), 4, '0'),
    'actor',
    NULL,
    '["Role ' || lpad(CAST(i AS text), 2, '0') || '"]'
FROM generate_series(1, 16) AS i;

INSERT INTO title_episode (tconst, parent_tconst, season_number, episode_number) VALUES
    ('tt0959621', 'tt0903747', 1, 1),
    ('tt1054724', 'tt0903747', 1, 2),
    ('tt0000010', 'tt0903747', 2, 1);
