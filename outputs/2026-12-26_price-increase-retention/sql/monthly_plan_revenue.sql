-- One row per month, monthly plan: payments, revenue and the lowest and highest amount paid
SELECT to_char(DATE_TRUNC('month', p.payment_date), 'YYYY-MM-DD') AS month,
       COUNT(*) AS payments, SUM(p.amount_usd) AS revenue_usd,
       MIN(p.amount_usd) AS min_amount, MAX(p.amount_usd) AS max_amount
FROM payments p
JOIN subscriptions s ON s.subscription_id = p.subscription_id
WHERE s.plan = 'monthly' AND p.payment_date >= DATE '2025-09-01' AND p.payment_date < DATE '2026-09-01'
GROUP BY 1 ORDER BY 1
