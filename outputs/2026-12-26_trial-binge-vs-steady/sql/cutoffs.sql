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
SELECT m.min_day1, h.min_share_pct,
       CASE WHEN n0 >= m.min_day1 AND n0 * 100 >= n7 * h.min_share_pct THEN 'binge then quiet'
            WHEN days7 >= 5 THEN 'steady' ELSE 'other' END AS pattern,
       COUNT(*) AS trials,
       COUNT(*) FILTER (WHERE outcome = 'converted') AS converted,
       COUNT(*) FILTER (WHERE NOT canceled_in_week) AS trials_past_week,
       COUNT(*) FILTER (WHERE outcome = 'converted' AND NOT canceled_in_week) AS converted_past_week
FROM a CROSS JOIN (VALUES (3), (5), (8)) m(min_day1) CROSS JOIN (VALUES (40), (50), (60)) h(min_share_pct)
GROUP BY 1, 2, 3 ORDER BY 1, 2, 3
