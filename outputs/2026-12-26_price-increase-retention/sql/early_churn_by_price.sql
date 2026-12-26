-- One row per join group, monthly plan: how many ended within 90 days of starting.
-- joined_at_10 had its whole 90 days before the increase; joined_at_12 had its whole 90 days closed by 2026-09-24
WITH g AS (
  SELECT CASE WHEN start_date >= DATE '2025-03-01' AND start_date < DATE '2025-06-27' THEN 'year_earlier'
              WHEN start_date >= DATE '2025-09-01' AND start_date + INTERVAL '90 days' < DATE '2026-03-01' THEN 'joined_at_10'
              WHEN start_date >= DATE '2026-03-01' AND start_date + INTERVAL '90 days' < DATE '2026-09-25' THEN 'joined_at_12' END AS join_group,
         start_date, end_date, start_date::date = DATE '2025-09-17' AS batch
  FROM subscriptions WHERE plan = 'monthly'
)
SELECT join_group, COUNT(*) AS joined,
       COUNT(*) FILTER (WHERE end_date < start_date + INTERVAL '90 days') AS ended_90d,
       COUNT(*) FILTER (WHERE batch) AS batch_joined,
       COUNT(*) FILTER (WHERE batch AND end_date < start_date + INTERVAL '90 days') AS batch_ended_90d,
       to_char(MIN(start_date), 'YYYY-MM-DD') AS first_start, to_char(MAX(start_date), 'YYYY-MM-DD') AS last_start
FROM g WHERE join_group IS NOT NULL
GROUP BY 1 ORDER BY 1
