-- Fingerprint: each query in sql/ was run again inside this wrapper, and the hash compared with the saved CSV in review_checks.py.
-- Columns are joined with commas in the order of the CSV header.
-- SELECT count(*) AS n, md5(string_agg(l, '|' ORDER BY l COLLATE "C")) AS h
-- FROM (SELECT concat_ws(',', <columns>) AS l FROM (<query>) q) x;

-- New subscriptions by month and plan: did fewer people join on the monthly plan after the increase?
SELECT to_char(date_trunc('month', start_date),'YYYY-MM') AS m, count(*) FILTER (WHERE plan='monthly') AS monthly, count(*) FILTER (WHERE plan='annual') AS annual, count(*) FILTER (WHERE plan='free') AS free FROM subscriptions WHERE start_date >= DATE '2025-10-01' AND start_date < DATE '2026-08-01' GROUP BY 1 ORDER BY 1;
