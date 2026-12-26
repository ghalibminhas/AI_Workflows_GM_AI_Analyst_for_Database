-- 1. Fingerprint of each saved query result, compared with data/query_*.csv in review_checks.py
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0, outcome,
         outcome_at::date - started_at::date AS cancel_day
  FROM trials
  WHERE ends_at < DATE '2026-09-25'
), a AS (
  SELECT t.trial_id, t.user_id, t.d0, t.outcome,
         (t.outcome = 'canceled' AND t.cancel_day <= 6) AS canceled_in_week,
         COUNT(s.session_id) AS n7,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS n0,
         COUNT(DISTINCT s.session_date) AS days7,
         COUNT(DISTINCT s.session_date) FILTER (WHERE s.session_date::date > t.d0) AS later7,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date < t.d0 + 4) AS n4,
         COUNT(DISTINCT s.session_date) FILTER (WHERE s.session_date::date < t.d0 + 4) AS days4,
         COUNT(DISTINCT s.session_date) FILTER (WHERE s.session_date::date > t.d0 AND s.session_date::date < t.d0 + 4) AS later4
  FROM t
  LEFT JOIN sessions s
    ON s.user_id = t.user_id
   AND s.session_date >= t.d0
   AND s.session_date < t.d0 + 7
   AND s.session_date < DATE '2026-09-25'
  GROUP BY 1, 2, 3, 4, 5
)
, p AS (
  SELECT a.*, u.country, u.device_type,
         CASE WHEN n0 >= 5 AND n0 * 2 >= n7 THEN 'binge then quiet' WHEN days7 >= 5 THEN 'steady' ELSE 'other' END AS pw,
         CASE WHEN n0 >= 5 AND n0 * 2 >= n4 THEN 'binge then quiet' WHEN days4 >= 3 THEN 'steady' ELSE 'other' END AS p4,
         CASE WHEN n7 < 5 THEN '00-04' WHEN n7 < 10 THEN '05-09' WHEN n7 < 15 THEN '10-14' WHEN n7 < 20 THEN '15-19' WHEN n7 < 30 THEN '20-29' ELSE '30+' END AS b7,
         CASE WHEN n4 < 5 THEN '00-04' WHEN n4 < 10 THEN '05-09' WHEN n4 < 15 THEN '10-14' WHEN n4 < 20 THEN '15-19' ELSE '20+' END AS b4,
         CASE WHEN n0 = 0 THEN 'none' WHEN n0 < 5 THEN 'light (1-4)' ELSE 'heavy (5+)' END AS d1,
         CASE WHEN outcome = 'converted' THEN 1 ELSE 0 END AS conv,
         CASE WHEN canceled_in_week THEN 'true' ELSE 'false' END AS ciw
  FROM a JOIN users u ON u.user_id = a.user_id
), r AS (
  SELECT 'pattern_week' AS q, concat_ws(',', pw, b7, ciw, COUNT(*), SUM(conv), SUM(n7), SUM(n0), SUM(days7)) AS line FROM p GROUP BY pw, b7, ciw
  UNION ALL SELECT 'pattern_4day', concat_ws(',', p4, b4, COUNT(*), SUM(conv), SUM(n4), SUM(n0), SUM(days4)) FROM p GROUP BY p4, b4
  UNION ALL SELECT 'return_4day', concat_ws(',', d1, later4, COUNT(*), SUM(conv)) FROM p GROUP BY d1, later4
  UNION ALL SELECT 'return_week', concat_ws(',', d1, later7, ciw, COUNT(*), SUM(conv)) FROM p GROUP BY d1, later7, ciw
  UNION ALL SELECT 'pattern_segments', concat_ws(',', pw, country, device_type, to_char(d0, 'YYYY-MM'), COUNT(*), SUM(conv)) FROM p GROUP BY pw, country, device_type, to_char(d0, 'YYYY-MM')
  UNION ALL SELECT 'cutoffs', concat_ws(',', x.m, x.h, x.pat, COUNT(*), SUM(conv), COUNT(*) FILTER (WHERE NOT canceled_in_week), SUM(conv) FILTER (WHERE NOT canceled_in_week))
    FROM (SELECT p.conv, p.canceled_in_week, m, h, CASE WHEN n0 >= m AND n0 * 100 >= n7 * h THEN 'binge then quiet' WHEN days7 >= 5 THEN 'steady' ELSE 'other' END AS pat
          FROM p CROSS JOIN (VALUES (3), (5), (8)) mm(m) CROSS JOIN (VALUES (40), (50), (60)) hh(h)) x GROUP BY x.m, x.h, x.pat
)
SELECT q, COUNT(*) AS result_rows, md5(string_agg(line, '|' ORDER BY line COLLATE "C")) AS fingerprint
FROM r GROUP BY q ORDER BY q
;
-- 2. How active cancelers were in days 1 to 4, by when they later canceled
WITH t AS (
  SELECT trial_id, user_id, started_at::date AS d0, outcome_at::date - started_at::date AS cancel_day
  FROM trials WHERE ends_at < DATE '2026-09-25' AND outcome = 'canceled'
), d AS (
  SELECT t.trial_id, CASE WHEN cancel_day <= 6 THEN 'days 5-7' WHEN cancel_day <= 9 THEN 'days 8-10' ELSE 'days 11-13' END AS canceled_on,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date = t.d0) AS n0,
         COUNT(s.session_id) FILTER (WHERE s.session_date::date > t.d0 AND s.session_date::date < t.d0 + 4) AS n1_3
  FROM t LEFT JOIN sessions s ON s.user_id = t.user_id AND s.session_date >= t.d0 AND s.session_date < t.d0 + 4
  GROUP BY 1, 2
)
SELECT canceled_on, COUNT(*) AS trials, ROUND(AVG(n0), 2) AS day1_sessions, ROUND(AVG(n1_3) / 3, 2) AS daily_sessions_days_2_to_4
FROM d GROUP BY 1 ORDER BY MIN(CASE canceled_on WHEN 'days 5-7' THEN 1 WHEN 'days 8-10' THEN 2 ELSE 3 END)
