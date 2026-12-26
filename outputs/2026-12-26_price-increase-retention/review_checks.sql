-- Fingerprint: each query in sql/ was run again inside this wrapper, and the hash compared with the saved CSV in review_checks.py.
-- Columns are joined with commas in the order of the CSV header.
-- SELECT count(*) AS n, md5(string_agg(l, '|' ORDER BY l COLLATE "C")) AS h
-- FROM (SELECT concat_ws(',', <columns>) AS l FROM (<query>) q) x;

-- New subscriptions by month and plan: did fewer people join on the monthly plan after the increase?
SELECT to_char(date_trunc('month', start_date),'YYYY-MM') AS m, count(*) FILTER (WHERE plan='monthly') AS monthly, count(*) FILTER (WHERE plan='annual') AS annual, count(*) FILTER (WHERE plan='free') AS free FROM subscriptions WHERE start_date >= DATE '2025-10-01' AND start_date < DATE '2026-08-01' GROUP BY 1 ORDER BY 1;

-- Second review. Monthly subscriptions active today by tenure, and how many came through a trial
SELECT CASE WHEN DATE '2026-09-25' - s.start_date < INTERVAL '6 months' THEN 'under 6 months' WHEN DATE '2026-09-25' - s.start_date < INTERVAL '12 months' THEN '6 to 12 months' WHEN DATE '2026-09-25' - s.start_date < INTERVAL '24 months' THEN '12 to 24 months' ELSE 'over 24 months' END AS tenure, COUNT(*) AS active, COUNT(t.user_id) AS from_trial FROM subscriptions s LEFT JOIN trials t ON t.user_id = s.user_id WHERE s.plan = 'monthly' AND s.start_date < DATE '2026-09-25' AND (s.end_date IS NULL OR s.end_date >= DATE '2026-09-25') GROUP BY 1 ORDER BY 1;

-- Leavers by month: last price paid, and days between the last payment and the end date
SELECT to_char(s.end_date,'YYYY-MM') AS m, count(*) AS leavers, count(*) FILTER (WHERE lp.last_amt = 12) AS last_paid_12, count(*) FILTER (WHERE lp.last_amt = 10) AS last_paid_10, count(*) FILTER (WHERE lp.last_amt IS NULL) AS never_paid, percentile_cont(0.5) WITHIN GROUP (ORDER BY s.end_date::date - lp.last_d::date) AS median_days_since_last_payment FROM subscriptions s LEFT JOIN LATERAL (SELECT p.amount_usd AS last_amt, p.payment_date AS last_d FROM payments p WHERE p.subscription_id = s.subscription_id ORDER BY p.payment_date DESC LIMIT 1) lp ON TRUE WHERE s.plan='monthly' AND s.end_date >= DATE '2026-03-01' AND s.end_date < DATE '2026-09-01' GROUP BY 1 ORDER BY 1;

-- April 2026 leavers who joined before the increase: how many $12 payments they made
SELECT count(*) AS leavers, count(*) FILTER (WHERE n12=0) AS never, count(*) FILTER (WHERE n12=1) AS once, count(*) FILTER (WHERE n12>=2) AS twice FROM (SELECT (SELECT count(*) FROM payments p WHERE p.subscription_id = s.subscription_id AND p.amount_usd = 12) AS n12 FROM subscriptions s WHERE s.plan='monthly' AND s.start_date < DATE '2026-03-01' AND s.end_date >= DATE '2026-04-01' AND s.end_date < DATE '2026-05-01') x;

-- Churn with and without the monthly subscriptions that never made a payment
WITH np AS (SELECT s.subscription_id FROM subscriptions s WHERE NOT EXISTS (SELECT 1 FROM payments p WHERE p.subscription_id = s.subscription_id)) SELECT CASE WHEN m < DATE '2026-03-01' THEN 'before' ELSE 'after' END AS period, (np.subscription_id IS NOT NULL) AS never_paid, count(*) AS active_at_start, count(*) FILTER (WHERE s.end_date < m + INTERVAL '1 month') AS churned FROM generate_series(DATE '2025-09-01', DATE '2026-08-01', INTERVAL '1 month') m JOIN subscriptions s ON s.plan='monthly' AND s.start_date < m AND (s.end_date IS NULL OR s.end_date >= m) LEFT JOIN np ON np.subscription_id = s.subscription_id GROUP BY 1,2 ORDER BY 1,2;
