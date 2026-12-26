-- One row per month and paid plan: subscriptions active at the start of the month and how many ended in it
WITH months AS (
  SELECT generate_series(DATE '2025-01-01', DATE '2026-08-01', INTERVAL '1 month') AS month_start
)
SELECT to_char(m.month_start, 'YYYY-MM-DD') AS month,
       s.plan,
       COUNT(*) AS active_at_start,
       COUNT(*) FILTER (WHERE s.end_date < m.month_start + INTERVAL '1 month') AS churned
FROM months m
JOIN subscriptions s
  ON s.plan IN ('monthly', 'annual')
 AND s.start_date < m.month_start
 AND (s.end_date IS NULL OR s.end_date >= m.month_start)
GROUP BY 1, 2
ORDER BY 1, 2
