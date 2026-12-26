-- One row per period, monthly plan: subscriptions that started and ended in the same calendar month, which the churn rate does not count
SELECT CASE WHEN start_date < DATE '2026-03-01' THEN 'before' ELSE 'after' END AS period,
       COUNT(*) AS started,
       COUNT(*) FILTER (WHERE end_date < DATE_TRUNC('month', start_date) + INTERVAL '1 month') AS ended_same_month
FROM subscriptions
WHERE plan = 'monthly' AND start_date >= DATE '2025-09-01' AND start_date < DATE '2026-09-01'
GROUP BY 1
ORDER BY 1
