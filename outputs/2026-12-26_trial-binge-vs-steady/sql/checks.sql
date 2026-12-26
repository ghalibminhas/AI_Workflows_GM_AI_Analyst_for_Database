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
SELECT (SELECT COUNT(*) FROM trials) AS all_trials,
       (SELECT COUNT(*) FROM trials WHERE ends_at >= DATE '2026-09-25') AS trials_left_out_open,
       (SELECT COUNT(*) FROM t) AS trials_kept,
       (SELECT COUNT(*) FROM t WHERE outcome = 'converted') AS converted_kept,
       (SELECT COUNT(*) FROM t WHERE outcome IS NULL) AS kept_without_outcome,
       (SELECT COUNT(DISTINCT user_id) FROM t) AS users_kept,
       (SELECT COUNT(*) FROM a) AS rows_after_sessions_join,
       (SELECT COUNT(*) FROM a JOIN users u ON u.user_id = a.user_id) AS rows_after_users_join,
       (SELECT SUM(n7) FROM a) AS sessions_in_join,
       (SELECT COUNT(*) FROM sessions s WHERE s.session_date < DATE '2026-09-25' AND EXISTS (SELECT 1 FROM t WHERE t.user_id = s.user_id AND s.session_date >= t.d0 AND s.session_date < t.d0 + 7)) AS sessions_direct,
       (SELECT MIN(cancel_day) + 1 FROM t WHERE outcome = 'canceled') AS earliest_cancel_trial_day,
       (SELECT to_char(MIN(d0), 'YYYY-MM-DD') FROM t) AS first_start,
       (SELECT to_char(MAX(d0), 'YYYY-MM-DD') FROM t) AS last_start
