# Movie Data Pipeline (MovieLens + OMDb)

## Overview
This project builds a simple ETL pipeline that:
- Reads MovieLens CSV files (`movies.csv`, `ratings.csv`)
- Enriches movie data using OMDb API
- Cleans and transforms the data
- Loads it into a relational database (SQLite)
- Answers analytics questions using SQL

## Tech Stack
- Python (pandas, requests)
- SQLite
- SQL

## Setup Instructions

### 1) Install dependencies
```bash
pip install pandas requests
```

### 2) Get OMDb API key
Create a free API key from OMDb: http://www.omdbapi.com/

### 3) Set environment variable
```bash
export OMDB_API_KEY="YOUR_KEY"
```

### 4) Place CSV files
Download MovieLens small dataset and keep these files in the same folder:
- movies.csv
- ratings.csv

### 5) Run ETL
```bash
python etl.py
```

This will create:
- `movies.db` (SQLite database)

## Files Included
- `etl.py` : ETL pipeline script
- `schema.sql` : Database schema
- `queries.sql` : Analytics SQL queries
- `README.md` : Project instructions

## Notes / Assumptions
- Movie year is extracted from MovieLens title format.
- OMDb search uses movie title and year to improve accuracy.
- Script is idempotent using `INSERT OR IGNORE` / `INSERT OR REPLACE`.
- Genres are normalized into separate tables for better analysis.
