-- One row per tenure band: monthly subscriptions active at the end of 2026-09-24, the group a rollback would reach
SELECT CASE WHEN DATE '2026-09-25' - s.start_date < INTERVAL '6 months' THEN 'under 6 months'
            WHEN DATE '2026-09-25' - s.start_date < INTERVAL '12 months' THEN '6 to 12 months'
            WHEN DATE '2026-09-25' - s.start_date < INTERVAL '24 months' THEN '12 to 24 months'
            ELSE 'over 24 months' END AS tenure,
       COUNT(*) AS active, COUNT(s.end_date) AS scheduled_to_cancel
FROM subscriptions s
WHERE s.plan = 'monthly' AND s.start_date < DATE '2026-09-25'
  AND (s.end_date IS NULL OR s.end_date >= DATE '2026-09-25')
GROUP BY 1 ORDER BY 1
