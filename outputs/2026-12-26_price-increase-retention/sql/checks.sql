-- One row: join row counts, ungated rows left out, and the date edges
SELECT (SELECT COUNT(*) FROM subscriptions) AS subs_rows,
       (SELECT COUNT(*) FROM subscriptions s JOIN users u ON u.user_id = s.user_id) AS subs_users_rows,
       (SELECT COUNT(*) FROM payments) AS payments_rows,
       (SELECT COUNT(*) FROM payments p JOIN subscriptions s ON s.subscription_id = p.subscription_id) AS payments_subs_rows,
       (SELECT COUNT(*) FROM subscriptions WHERE plan = 'monthly' AND start_date >= DATE '2026-03-01' AND start_date < DATE '2026-09-25'
         AND start_date + INTERVAL '90 days' >= DATE '2026-09-25') AS open_90d_left_out,
       (SELECT COUNT(*) FROM subscriptions s JOIN trials t ON t.user_id = s.user_id
         WHERE s.plan IN ('monthly','annual') AND s.start_date < DATE '2026-08-01') AS trial_subs_in_churn_base,
       (SELECT to_char(MIN(payment_date), 'YYYY-MM-DD') FROM payments) AS first_payment,
       (SELECT to_char(MAX(payment_date), 'YYYY-MM-DD') FROM payments) AS last_payment
