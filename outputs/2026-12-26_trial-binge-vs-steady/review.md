# Review: Do day-one bingers convert worse than steady trial users?

**Verdict:** Think on it

The numbers hold and the gap is large under every test. What they cannot show is that spreading use causes conversion, so they support a test of the emails, not a promise of what the emails would deliver.

## Findings
1. **Reasoning: the gap is an association, and one chart title read as cause and effect** (analysis.py, title of conversion_by_return_days.png)
   Why it matters: users who already intend to pay may simply keep coming back. Cancelers who left on days 11 to 13 were already down to 1.25 sessions a day on days 2 to 4, against 4.55 on day one, so going quiet may be an early sign of low interest that an email cannot change.
   Fix: reword the title (small change), and settle the cause with a randomized test of the emails (rework).
   Changed after the review: the title was reworded. The cause remains untested.
2. **Reasoning: "quiet" is relative in the main definition** (sql/pattern_week.sql, pattern)
   Why it matters: bingers were still active on 4.3 of 7 days on average, so the 13.2% rate understates how badly users who truly disappear do.
   Fix: report the strict version next to it, already in data/return_comparisons.csv: a heavy day one and at most 2 later active days (small change, in the brief).
3. **Reasoning: a heavy day one still goes with somewhat lower conversion among users who come back** (data/return_comparisons.csv)
   Why it matters: 76.2% against 82.8% for a light day one, among users active on all of days 2 to 4. The analysis does not explain it, so "bingeing is harmless" would be too strong.
   Fix: state the difference and that it is unexplained (small change, in the brief).

## Checked
- Script: reran clean, and the headline numbers match the saved tables.
- Saved results: all 7 queries were rerun against the database and match their files.
- Joins: 1,553 trials before and after joining sessions and users, so nothing was counted twice. Sessions in the join match a direct count (28,251).
- Grain: one row per trial and one trial per user (1,553 users).
- Open trials: 520 of 2,073 trials were still running and are left out. None of the 1,553 kept lacks an outcome.
- Totals: every split adds up to 1,553 trials and 828 conversions.
- Dates: no query uses the real date, and trial starts run from 2026-08-01 to 2026-09-10, so September starts are partial.
- Early cancellation: nobody canceled before trial day 5, so the comparison on days 1 to 4 cannot be distorted by people who had already left.
- Segments: the gap is at least 62 percentage points in every country, device and start month.
- Definitions: the gap is 61 to 76 percentage points under all 9 cut-offs tried for a binge.

## Not checked
- Whether going quiet causes users not to convert, or only signals that they were never going to.
- Whether an email can bring quiet users back. Beam's database holds no email sends or opens, so any onboarding emails these users already received are not accounted for.
- Whether converted users stay after their first payment.
- What users did on day one. Minutes and activity type were not compared, only the number of sessions.
- Whether the pattern holds beyond the first six weeks of trials, the only ones that have finished.
