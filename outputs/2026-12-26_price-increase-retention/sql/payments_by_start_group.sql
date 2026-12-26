-- One row per period and start group, monthly plan: payments and revenue, with the two one-day signup batches and trial conversions apart
SELECT CASE WHEN p.payment_date < DATE '2026-03-01' THEN 'before' ELSE 'after' END AS period,
       CASE WHEN s.start_date::date = DATE '2025-09-17' THEN 'batch_2025_09_17'
            WHEN s.start_date::date = DATE '2026-07-30' THEN 'batch_2026_07_30'
            WHEN t.user_id IS NOT NULL THEN 'from_trial'
            ELSE 'everyone_else' END AS start_group,
       COUNT(*) AS payments, SUM(p.amount_usd)::int AS revenue_usd
FROM payments p
JOIN subscriptions s ON s.subscription_id = p.subscription_id
LEFT JOIN trials t ON t.user_id = s.user_id
WHERE s.plan = 'monthly' AND p.payment_date >= DATE '2025-09-01' AND p.payment_date < DATE '2026-09-01'
GROUP BY 1, 2
ORDER BY 1, 2
