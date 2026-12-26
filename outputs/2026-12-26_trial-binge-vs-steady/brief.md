# Do trial users who binge on day one and then go quiet convert worse than steady users?

For the head of growth · Data to 2026-09-24 · Review verdict: Think on it

## Objective
This brief compares trial users who packed their first week into day one with those who spread it out. It informs whether the onboarding emails should push trial users to spread their first week out.

## Key Takeaways
- **Yes, they convert far worse.** 13.2% of users who binged on day one and then went quiet became paying customers, against 82.5% of steady users, a gap of 69.3 percentage points. Among users still in their trial after day 7 and with the same number of sessions, the gap is still 55.2 points.
- **Going quiet is the warning sign, not the binge.** Quiet users who did not binge converted even less often, at 8.0%. Users with a heavy day one who came back on at least 5 of the next 6 days converted at 79.9%, against 1.5% (1 of 67) for those who came back on 2 days or fewer.
- **This does not prove that emails would lift conversion.** Users who already mean to pay may simply keep coming back. Only a test can tell whether bringing quiet users back changes what they do.

## Recommendations
- **Push trial users to come back the next day, not to hold back on day one.** A heavy day one followed by regular use still converts well, so there is little to gain from discouraging it.
- **Send the emails to anyone who goes quiet in days 2 to 4, not only to bingers.** Bingers were 212 of the finished trials, against 411 other quiet users who converted no better. Nobody canceled before day 5, so days 2 to 4 are the time to reach them.
- **Run it as a test before rolling it out.** Give a random half of new trial users the new emails and compare conversion to paid, not only days active. If more users come back but conversion does not move, going quiet was only a sign of low interest, and the emails should not be built around it.

## Analysis

### Users who go quiet rarely convert, with or without a binge on day one
![Bar chart of trial conversion: binge then quiet 13%, other quiet users 8%, steady 82%](charts/conversion_by_pattern.png)

Bingers had at least 5 sessions on day one, and those made up at least half of their first week. Steady users were active on 5 or more of the 7 days. Bingers converted at 13.2% (28 of 212), other quiet users at 8.0% (33 of 411) and steady users at 82.5% (767 of 930), against 53.3% for all finished trials. "Quiet" is relative here: bingers were still active on 4.3 of 7 days on average, against 6.5 for steady users. Source: `data/conversion_by_pattern.csv`.

### Steady users convert better than bingers at every level of activity
![Line chart of conversion by sessions in the first week, steady users above bingers in every band](charts/conversion_by_volume.png)

Steady users also use the app more, so this chart compares users with a similar number of sessions, and only those still in their trial after day 7. Steady users convert at 40.3% with 5 to 9 sessions and 97.7% with 30 or more, against 11.1% and 31.2% for bingers. Matched this way, the gap is 55.2 percentage points (95% range 48.2 to 62.2). Each point on the binge line rests on only 16 to 45 users, so read its level, not its ups and downs. Source: `data/conversion_by_volume.csv` and `data/gaps.csv`.

### Conversion tracks how many days users come back, far more than how heavy day one was
![Line chart of conversion by days active in days 2 to 4, for heavy and light first days](charts/conversion_by_return_days.png)

This looks only at days 1 to 4, before anyone had canceled. Users with a heavy day one converted at 6.7% if they did not return on days 2 to 4, and at 76.2% if they returned on all three. The same comparison for a light day one is 10.0% and 82.8%. Among those who returned on all three days, a heavy day one goes with conversion 6.7 percentage points lower (95% range 1.0 to 12.3), a difference this analysis does not explain. Source: `data/conversion_by_return_days.csv` and `data/return_comparisons.csv`.

## Checks

### Verified
- The script reran clean, and the headline numbers match the saved tables.
- All 7 queries were run again on the database, and every result matches its saved file.
- Joining tables did not duplicate any rows: 1,553 trials before and after, with one trial per user.
- 520 of 2,073 trials were still running on 2026-09-24 and are left out. Every trial kept has an outcome.
- Every split adds up exactly to 1,553 trials and 828 conversions.
- Trial starts run from 2026-08-01 to 2026-09-10, so September starts are partial.
- Nobody canceled before day 5 of the trial. On days 1 to 4 alone, with the same number of sessions, the gap is 49.5 percentage points.
- The gap is at least 62 percentage points in every country, on every device and in both start months.
- The gap stays between 61 and 76 percentage points under 9 different definitions of a binge.

### Not verified
- Whether going quiet causes users not to convert, or only signals that they were never going to. This is the main review finding still open. Even users who canceled on days 11 to 13 had already dropped from 4.55 sessions on day one to 1.25 a day on days 2 to 4, which fits low interest from the start.
- Whether an email can bring quiet users back. Beam's database holds no email sends or opens, so any onboarding emails these users already received are not accounted for.
- Whether converted users stay after their first payment.
- What users did on day one. Minutes and activity type were not compared, only the number of sessions.
- Whether the pattern holds beyond the first six weeks of trials, the only ones that have finished.

## How this was made
Tables used: trials, sessions and users in the Beam database.
Queries are in `outputs/2026-12-26_trial-binge-vs-steady/sql/` and the script is `outputs/2026-12-26_trial-binge-vs-steady/analysis.py`.
Rerun it with `poetry run python outputs/2026-12-26_trial-binge-vs-steady/analysis.py`.
