-- One row per period, plan, segment type and segment value.
-- active_at_start is summed over the months of the period, so churned / active_at_start is an average monthly churn rate
WITH months AS (
  SELECT m AS month_start,
         CASE WHEN m < DATE '2025-09-01' THEN 'year_earlier'
              WHEN m < DATE '2026-03-01' THEN 'before' ELSE 'after' END AS period
  FROM generate_series(DATE '2025-03-01', DATE '2026-08-01', INTERVAL '1 month') AS m
), base AS (
  SELECT m.period, s.plan, u.country, u.device_type,
         CASE WHEN m.month_start - s.start_date < INTERVAL '6 months' THEN 'under 6 months'
              WHEN m.month_start - s.start_date < INTERVAL '12 months' THEN '6 to 12 months'
              WHEN m.month_start - s.start_date < INTERVAL '24 months' THEN '12 to 24 months'
              ELSE 'over 24 months' END AS tenure,
         (s.end_date IS NOT NULL AND s.end_date < m.month_start + INTERVAL '1 month')::int AS churned
  FROM months m
  JOIN subscriptions s
    ON s.plan IN ('monthly', 'annual')
   AND s.start_date < m.month_start
   AND (s.end_date IS NULL OR s.end_date >= m.month_start)
  JOIN users u ON u.user_id = s.user_id
)
SELECT period, plan,
       CASE WHEN GROUPING(tenure) = 0 THEN 'tenure' WHEN GROUPING(country) = 0 THEN 'country'
            WHEN GROUPING(device_type) = 0 THEN 'device' ELSE 'all' END AS segment_type,
       COALESCE(tenure, country, device_type, 'all') AS segment,
       COUNT(*) AS active_at_start,
       SUM(churned) AS churned
FROM base
GROUP BY GROUPING SETS ((period, plan), (period, plan, tenure), (period, plan, country), (period, plan, device_type))
ORDER BY 1, 2, 3, 4
