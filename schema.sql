-- schema.sql

-- Movies table (enriched from OMDb)
CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    year INTEGER,
    genres_raw TEXT,

    imdb_id TEXT UNIQUE,
    director TEXT,
    plot TEXT,
    language TEXT,
    country TEXT,
    awards TEXT,
    imdb_rating REAL,
    imdb_votes INTEGER,
    box_office INTEGER
);

-- Genres normalized table
CREATE TABLE IF NOT EXISTS genres (
    genre_id INTEGER PRIMARY KEY AUTOINCREMENT,
    genre_name TEXT UNIQUE NOT NULL
);

-- Movie-Genre mapping (many-to-many)
CREATE TABLE IF NOT EXISTS movie_genres (
    movie_id INTEGER NOT NULL,
    genre_id INTEGER NOT NULL,
    PRIMARY KEY (movie_id, genre_id),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY (genre_id) REFERENCES genres(genre_id)
);

-- Ratings table
CREATE TABLE IF NOT EXISTS ratings (
    user_id INTEGER NOT NULL,
    movie_id INTEGER NOT NULL,
    rating REAL NOT NULL,
    rating_timestamp INTEGER,
    PRIMARY KEY (user_id, movie_id, rating_timestamp),
    FOREIGN KEY (movie_id) REFERENCES movies(movie_id)
);
