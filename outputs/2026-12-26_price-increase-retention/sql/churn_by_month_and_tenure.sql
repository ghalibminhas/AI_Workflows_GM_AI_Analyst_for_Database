-- One row per month and tenure band, monthly plan only; the 2025-09-17 batch is counted separately so it can be taken out
WITH months AS (
  SELECT generate_series(DATE '2025-09-01', DATE '2026-08-01', INTERVAL '1 month') AS month_start
)
SELECT to_char(m.month_start, 'YYYY-MM-DD') AS month,
       CASE WHEN m.month_start - s.start_date < INTERVAL '6 months' THEN 'under 6 months'
            WHEN m.month_start - s.start_date < INTERVAL '12 months' THEN '6 to 12 months'
            WHEN m.month_start - s.start_date < INTERVAL '24 months' THEN '12 to 24 months'
            ELSE 'over 24 months' END AS tenure,
       COUNT(*) AS active_at_start,
       COUNT(*) FILTER (WHERE s.end_date < m.month_start + INTERVAL '1 month') AS churned,
       COUNT(*) FILTER (WHERE s.start_date::date = DATE '2025-09-17') AS batch_active,
       COUNT(*) FILTER (WHERE s.start_date::date = DATE '2025-09-17' AND s.end_date < m.month_start + INTERVAL '1 month') AS batch_churned
FROM months m
JOIN subscriptions s
  ON s.plan = 'monthly'
 AND s.start_date < m.month_start
 AND (s.end_date IS NULL OR s.end_date >= m.month_start)
GROUP BY 1, 2
ORDER BY 1, 2
