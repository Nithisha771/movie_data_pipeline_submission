import os
import re
import time
import sqlite3
import requests
import pandas as pd

DB_NAME = "movies.db"
MOVIES_CSV = "movies.csv"
RATINGS_CSV = "ratings.csv"
OMDB_API_KEY = os.getenv("OMDB_API_KEY")  # export OMDB_API_KEY="xxxx"
OMDB_URL = "http://www.omdbapi.com/"


def extract_year(title: str):
    """MovieLens title format example: Toy Story (1995)"""
    match = re.search(r"\((\d{4})\)$", str(title))
    return int(match.group(1)) if match else None


def clean_title(title: str):
    """Remove year from title for OMDb search."""
    return re.sub(r"\s*\(\d{4}\)$", "", str(title)).strip()


def parse_money(value: str):
    """Convert "$373,554,033" -> 373554033"""
    if not value or value == "N/A":
        return None
    value = value.replace("$", "").replace(",", "").strip()
    return int(value) if value.isdigit() else None


def parse_votes(value: str):
    """Convert "1,234,567" -> 1234567"""
    if not value or value == "N/A":
        return None
    value = value.replace(",", "").strip()
    return int(value) if value.isdigit() else None


def fetch_omdb_details(title: str, year: int = None):
    """Query OMDb by title and year."""
    if not OMDB_API_KEY:
        return {}

    params = {
        "apikey": OMDB_API_KEY,
        "t": title,
        "type": "movie"
    }
    if year:
        params["y"] = year

    try:
        r = requests.get(OMDB_URL, params=params, timeout=10)
        data = r.json()

        if data.get("Response") == "True":
            return data
        return {}

    except Exception:
        return {}


def init_db(conn):
    with open("schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()


def upsert_movie(conn, row):
    conn.execute("""
        INSERT OR REPLACE INTO movies (
            movie_id, title, year, genres_raw,
            imdb_id, director, plot, language, country, awards,
            imdb_rating, imdb_votes, box_office
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        int(row["movieId"]),
        row["title"],
        row["year"],
        row["genres"],

        row.get("imdbID"),
        row.get("Director"),
        row.get("Plot"),
        row.get("Language"),
        row.get("Country"),
        row.get("Awards"),
        row.get("imdbRating"),
        row.get("imdbVotes"),
        row.get("BoxOffice")
    ))


def upsert_genre(conn, genre_name):
    conn.execute("INSERT OR IGNORE INTO genres (genre_name) VALUES (?)", (genre_name,))
    cur = conn.execute("SELECT genre_id FROM genres WHERE genre_name = ?", (genre_name,))
    return cur.fetchone()[0]


def upsert_movie_genre(conn, movie_id, genre_id):
    conn.execute("""
        INSERT OR IGNORE INTO movie_genres (movie_id, genre_id)
        VALUES (?, ?)
    """, (movie_id, genre_id))


def insert_ratings(conn, ratings_df):
    for _, r in ratings_df.iterrows():
        conn.execute("""
            INSERT OR IGNORE INTO ratings (user_id, movie_id, rating, rating_timestamp)
            VALUES (?, ?, ?, ?)
        """, (
            int(r["userId"]),
            int(r["movieId"]),
            float(r["rating"]),
            int(r["timestamp"])
        ))


def main():
    print("📌 Reading CSV files...")
    movies_df = pd.read_csv(MOVIES_CSV)
    ratings_df = pd.read_csv(RATINGS_CSV)

    movies_df["year"] = movies_df["title"].apply(extract_year)
    movies_df["clean_title"] = movies_df["title"].apply(clean_title)

    conn = sqlite3.connect(DB_NAME)
    init_db(conn)

    print("📌 Enriching movies with OMDb API...")
    enriched_rows = []

    for _, row in movies_df.iterrows():
        title = row["clean_title"]
        year = row["year"]

        omdb = fetch_omdb_details(title, year)

        enriched = row.to_dict()

        enriched["imdbID"] = omdb.get("imdbID")
        enriched["Director"] = omdb.get("Director")
        enriched["Plot"] = omdb.get("Plot")
        enriched["Language"] = omdb.get("Language")
        enriched["Country"] = omdb.get("Country")
        enriched["Awards"] = omdb.get("Awards")

        imdb_rating = omdb.get("imdbRating")
        enriched["imdbRating"] = float(imdb_rating) if imdb_rating and imdb_rating != "N/A" else None

        enriched["imdbVotes"] = parse_votes(omdb.get("imdbVotes"))
        enriched["BoxOffice"] = parse_money(omdb.get("BoxOffice"))

        enriched_rows.append(enriched)

        # avoid rate limiting
        if OMDB_API_KEY:
            time.sleep(0.2)

    enriched_df = pd.DataFrame(enriched_rows)

    print("📌 Loading movies + genres into DB...")
    for _, r in enriched_df.iterrows():
        upsert_movie(conn, r)

        # genre split (bonus)
        genres = str(r["genres"]).split("|")
        for g in genres:
            g = g.strip()
            if g and g != "(no genres listed)":
                genre_id = upsert_genre(conn, g)
                upsert_movie_genre(conn, int(r["movieId"]), genre_id)

    print("📌 Loading ratings into DB...")
    insert_ratings(conn, ratings_df)

    conn.commit()
    conn.close()

    print("✅ ETL completed successfully!")


if __name__ == "__main__":
    main()
