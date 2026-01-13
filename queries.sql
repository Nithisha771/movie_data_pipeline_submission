-- queries.sql

-- 1) Which movie has the highest average rating?
SELECT
    m.title,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(*) AS total_ratings
FROM ratings r
JOIN movies m ON m.movie_id = r.movie_id
GROUP BY m.movie_id
ORDER BY avg_rating DESC, total_ratings DESC
LIMIT 1;


-- 2) Top 5 genres with highest average rating
SELECT
    g.genre_name,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(*) AS total_ratings
FROM ratings r
JOIN movie_genres mg ON mg.movie_id = r.movie_id
JOIN genres g ON g.genre_id = mg.genre_id
GROUP BY g.genre_id
ORDER BY avg_rating DESC, total_ratings DESC
LIMIT 5;


-- 3) Director with most movies
SELECT
    director,
    COUNT(*) AS total_movies
FROM movies
WHERE director IS NOT NULL AND director != 'N/A'
GROUP BY director
ORDER BY total_movies DESC
LIMIT 1;


-- 4) Average rating of movies released each year
SELECT
    m.year,
    ROUND(AVG(r.rating), 2) AS avg_rating,
    COUNT(*) AS total_ratings
FROM ratings r
JOIN movies m ON m.movie_id = r.movie_id
WHERE m.year IS NOT NULL
GROUP BY m.year
ORDER BY m.year;
