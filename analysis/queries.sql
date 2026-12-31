-- Questions answered in SQL (SQLite). Run them all with:  python analysis/run_sql.py
-- Table: survey, one row per person (see data/README.md)

-- name: 1. Who answered?
SELECT role, COUNT(*) AS people,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS percent
FROM survey
GROUP BY role
ORDER BY people DESC;

-- name: 2. How does pay differ by country?
-- Only countries with 10 or more working people, so one salary cannot decide an average.
SELECT country, COUNT(*) AS people, ROUND(AVG(pay_usd)) AS average_pay
FROM survey
WHERE is_working = 'Yes'
GROUP BY country
HAVING COUNT(*) >= 10
ORDER BY average_pay DESC;

-- name: 3. Which roles pay best within the United States?
SELECT role, COUNT(*) AS people, ROUND(AVG(pay_usd)) AS average_pay,
       CASE WHEN COUNT(*) < 10 THEN 'too few people' ELSE '' END AS caution
FROM survey
WHERE is_working = 'Yes' AND country = 'United States'
GROUP BY role
ORDER BY average_pay DESC;

-- name: 4. What pay range does the middle person fall in, in each country group?
WITH ranked AS (
    SELECT country_group, pay_band,
           ROW_NUMBER() OVER (PARTITION BY country_group ORDER BY pay_band_order) AS position,
           COUNT(*) OVER (PARTITION BY country_group) AS people
    FROM survey
    WHERE is_working = 'Yes'
)
SELECT country_group, people, pay_band AS middle_pay_range
FROM ranked
WHERE position = (people + 1) / 2
ORDER BY country_group;

-- name: 5. Do career switchers earn less? (compared within each country group)
SELECT country_group,
       SUM(switched_career = 'Yes') AS switchers,
       ROUND(AVG(CASE WHEN switched_career = 'Yes' THEN pay_usd END)) AS switchers_pay,
       SUM(switched_career = 'No') AS others,
       ROUND(AVG(CASE WHEN switched_career = 'No' THEN pay_usd END)) AS others_pay
FROM survey
WHERE is_working = 'Yes'
GROUP BY country_group
ORDER BY country_group;

-- name: 6. Do career switchers find it harder to get in?
SELECT switched_career, COUNT(*) AS people,
       ROUND(100.0 * AVG(difficulty_order >= 4), 1) AS percent_found_it_hard
FROM survey
GROUP BY switched_career;

-- name: 7. What are people least happy with?
WITH scores AS (
    SELECT 'Salary' AS topic, sat_salary AS score FROM survey WHERE is_working = 'Yes'
    UNION ALL SELECT 'Promotion chances', sat_promotion FROM survey WHERE is_working = 'Yes'
    UNION ALL SELECT 'Management', sat_management FROM survey WHERE is_working = 'Yes'
    UNION ALL SELECT 'Learning new things', sat_learning FROM survey WHERE is_working = 'Yes'
    UNION ALL SELECT 'Work-life balance', sat_work_life FROM survey WHERE is_working = 'Yes'
    UNION ALL SELECT 'Coworkers', sat_coworkers FROM survey WHERE is_working = 'Yes'
)
SELECT topic, COUNT(score) AS answers, ROUND(AVG(score), 2) AS average_out_of_10
FROM scores
GROUP BY topic
ORDER BY average_out_of_10;

-- name: 8. What do people want most in their next job, by how happy they are with their pay?
WITH grouped AS (
    SELECT CASE WHEN sat_salary <= 3 THEN '1. Unhappy (0-3)'
                WHEN sat_salary <= 6 THEN '2. In between (4-6)'
                ELSE '3. Happy (7-10)' END AS happiness_with_pay, top_priority
    FROM survey
    WHERE is_working = 'Yes' AND sat_salary IS NOT NULL
)
SELECT happiness_with_pay, COUNT(*) AS people,
       ROUND(100.0 * AVG(top_priority = 'Better Salary'), 1) AS better_salary,
       ROUND(100.0 * AVG(top_priority = 'Remote Work'), 1) AS remote_work,
       ROUND(100.0 * AVG(top_priority = 'Good Work/Life Balance'), 1) AS work_life_balance,
       ROUND(100.0 * AVG(top_priority = 'Good Culture'), 1) AS good_culture
FROM grouped
GROUP BY happiness_with_pay
ORDER BY happiness_with_pay;
