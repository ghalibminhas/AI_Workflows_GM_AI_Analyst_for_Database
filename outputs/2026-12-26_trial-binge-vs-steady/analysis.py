"""Do day-one bingers who go quiet convert worse than steady trial users?

Reads the saved query results in data/, computes every rate and comparison,
runs the checks, and writes the result tables and charts.
Run from the repo root: poetry run python outputs/2026-12-26_trial-binge-vs-steady/analysis.py
"""

import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(RUN.parents[1]))
from helpers import charts, checks  # noqa: E402

DATA, CHARTS = RUN / "data", RUN / "charts"
BINGE, STEADY, OTHER = "binge then quiet", "steady", "other"
SOURCE = "Trials that ended by 2026-09-24. Source: trials, sessions."


def q(name):
    return pd.read_csv(DATA / f"query_{name}.csv")


def rate(df, by):
    out = df.groupby(by, as_index=False)[["trials", "converted"]].sum()
    out["conversion_pct"] = 100 * out.converted / out.trials
    return out


def gap(df, band=None):
    """Steady minus binge conversion in points, with a 95% interval.

    With `band`, steady users are reweighted to the bingers' mix of bands, so
    both groups are compared at the same amount of activity.
    """
    keys = [band] if band else []
    g = df[df.pattern.isin([BINGE, STEADY])].groupby(["pattern"] + keys)[["trials", "converted"]].sum()
    b, s = g.loc[BINGE], g.loc[STEADY]
    if band:
        s = s.loc[b.index]  # a band with bingers but no steady users would raise here
        w = b.trials / b.trials.sum()
    else:
        w = 1.0
    pb, ps = b.converted / b.trials, s.converted / s.trials
    var = w**2 * (pb * (1 - pb) / b.trials + ps * (1 - ps) / s.trials)
    total = (lambda v: v.sum()) if band else (lambda v: v)
    binge, steady, se = total(w * pb), total(w * ps), total(var) ** 0.5
    diff = steady - binge
    return {"binge_trials": int(total(b.trials)), "steady_trials": int(total(s.trials)),
            "binge_pct": 100 * binge, "steady_pct": 100 * steady, "gap_pp": 100 * diff,
            "low_pp": 100 * (diff - 1.96 * se), "high_pp": 100 * (diff + 1.96 * se)}


def two_rates(df, mask_a, mask_b):
    a, b = df[mask_a][["trials", "converted"]].sum(), df[mask_b][["trials", "converted"]].sum()
    pa, pb = a.converted / a.trials, b.converted / b.trials
    se = (pa * (1 - pa) / a.trials + pb * (1 - pb) / b.trials) ** 0.5
    return {"a_trials": a.trials, "a_pct": 100 * pa, "b_trials": b.trials, "b_pct": 100 * pb,
            "b_minus_a_pp": 100 * (pb - pa), "low_pp": 100 * (pb - pa - 1.96 * se),
            "high_pp": 100 * (pb - pa + 1.96 * se)}


week, four = q("pattern_week"), q("pattern_4day")
ret4, ret7 = q("return_4day"), q("return_week")
seg, cut, chk = q("pattern_segments"), q("cutoffs"), q("checks").iloc[0]
past = week[~week.canceled_in_week]

# 1. Conversion by first-week pattern, with each group's size and activity
pattern = week.groupby("pattern", as_index=False)[["trials", "converted", "sessions", "day1_sessions", "active_days"]].sum()
pattern["conversion_pct"] = 100 * pattern.converted / pattern.trials
pattern["share_of_trials_pct"] = 100 * pattern.trials / pattern.trials.sum()
pattern["avg_active_days"] = pattern.active_days / pattern.trials
pattern["avg_sessions"] = pattern.sessions / pattern.trials
pattern["day1_share_pct"] = 100 * pattern.day1_sessions / pattern.sessions
overall = 100 * week.converted.sum() / week.trials.sum()

# 2. The gap, raw and with activity and early cancellation taken out
gaps = pd.DataFrame([
    {"comparison": "first week, all trials", **gap(week)},
    {"comparison": "first week, still in trial after day 7", **gap(past)},
    {"comparison": "first week, still in trial after day 7, same number of sessions", **gap(past, "week_sessions")},
    {"comparison": "days 1 to 4, all trials", **gap(four)},
    {"comparison": "days 1 to 4, all trials, same number of sessions", **gap(four, "sessions_4d")},
])
by_volume = rate(past, ["pattern", "week_sessions"])

# 3. Heavy or light day one, by days the user came back
back4 = rate(ret4, ["day1_use", "later_days_active_2_to_4"])
heavy7, light7 = ret7.day1_use == "heavy (5+)", ret7.day1_use == "light (1-4)"
few, most = ret7.later_days_active_2_to_7 <= 2, ret7.later_days_active_2_to_7 >= 5
stay = ~ret7.canceled_in_week
h4, l4, all3 = ret4.day1_use == "heavy (5+)", ret4.day1_use == "light (1-4)", ret4.later_days_active_2_to_4 == 3
back = pd.DataFrame([
    {"comparison": "heavy day one: back on 0-2 later days (a) vs 5-6 (b), first week", **two_rates(ret7, heavy7 & few, heavy7 & most)},
    {"comparison": "same, still in trial after day 7", **two_rates(ret7, heavy7 & few & stay, heavy7 & most & stay)},
    {"comparison": "back on 0-2 later days: heavy day one (a) vs light (b), first week", **two_rates(ret7, heavy7 & few, light7 & few)},
    {"comparison": "back on 5-6 later days: heavy day one (a) vs light (b), first week", **two_rates(ret7, heavy7 & most, light7 & most)},
    {"comparison": "back on all of days 2-4: heavy day one (a) vs light (b)", **two_rates(ret4, h4 & all3, l4 & all3)},
])

# 4. Does the gap hold in every segment and under other definitions of a binge?
seg_rows = [{"segment": col, "value": v, **gap(d)}
            for col in ["country", "device_type", "start_month"] for v, d in seg.groupby(col)]
segments = pd.DataFrame(seg_rows)
cut_rows = []
for (d1, share), d in cut.groupby(["min_day1", "min_share_pct"]):
    p = d[["pattern", "trials_past_week", "converted_past_week"]].set_axis(["pattern", "trials", "converted"], axis=1)
    cut_rows.append({"min_day1": d1, "min_share_pct": share, **gap(d),
                     "gap_past_week_pp": gap(p)["gap_pp"]})
cutoffs = pd.DataFrame(cut_rows)

for name, df in {"conversion_by_pattern": pattern, "gaps": gaps, "conversion_by_volume": by_volume,
                 "conversion_by_return_days": back4, "return_comparisons": back,
                 "gap_by_segment": segments, "gap_by_cutoff": cutoffs}.items():
    df.round(2).to_csv(DATA / f"{name}.csv", index=False)

# Charts
p = pattern.set_index("pattern").conversion_pct
charts.save(charts.bar(
    ["Binge then quiet", "Other quiet users", "Steady"], [p[BINGE], p[OTHER], p[STEADY]],
    "Quiet users rarely convert, whether or not they binged on day one",
    highlight="Binge then quiet", ylabel="Trials converted to paid (%)", source=SOURCE), CHARTS / "conversion_by_pattern.png")
v = by_volume.pivot(index="week_sessions", columns="pattern", values="conversion_pct").loc[["05-09", "10-14", "15-19", "20-29", "30+"]]
fig = charts.line(["5-9", "10-14", "15-19", "20-29", "30+"], {"Binge then quiet": v[BINGE], "Steady": v[STEADY]},
                  "Steady users convert better at every level of activity", highlight="Binge then quiet",
                  ylabel="Trials converted to paid (%)", source=SOURCE + " Trials still running after day 7.")
fig.axes[0].set(ylim=(0, 100), xlabel="Sessions in the first week")
fig.tight_layout(rect=(0, 0.03, 1, 1))
charts.save(fig, CHARTS / "conversion_by_volume.png")
r = back4.pivot(index="later_days_active_2_to_4", columns="day1_use", values="conversion_pct")
fig = charts.line(["0", "1", "2", "3"], {"Heavy day one (5+ sessions)": r["heavy (5+)"], "Light day one (1-4)": r["light (1-4)"]},
                  "Conversion tracks coming back, far more than how heavy day one was", highlight="Heavy day one (5+ sessions)",
                  ylabel="Trials converted to paid (%)", source=SOURCE)
fig.axes[0].set(ylim=(0, 100), xlabel="Days active out of days 2, 3 and 4")
fig.tight_layout(rect=(0, 0.03, 1, 1))
charts.save(fig, CHARTS / "conversion_by_return_days.png")

pd.set_option("display.width", 220, "display.max_columns", 30, "display.max_colwidth", 70)
print(f"All matured trials: {overall:.1f}% converted\n")
for title, df in [("By pattern", pattern), ("Steady minus binge", gaps), ("By volume, past day 7", by_volume),
                  ("By days back, days 2-4", back4), ("Return comparisons", back), ("Segments", segments), ("Cut-offs", cutoffs)]:
    print(f"{title}\n{df.round(1).to_string(index=False)}\n")

print("Checks")
for name, df in {"pattern_week": week, "pattern_4day": four, "return_4day": ret4, "return_week": ret7, "pattern_segments": seg}.items():
    for col, tot in [("trials", chk.trials_kept), ("converted", chk.converted_kept)]:
        c = checks.parts_sum_to_total(df[col], tot, tolerance=0)
        print(f"- {name} {col}: {c['summary']}")
        assert c["ok"]
for col, tot in [("trials", chk.trials_kept), ("converted", chk.converted_kept)]:
    assert (cut.groupby(["min_day1", "min_share_pct"])[col].sum() == tot).all()
print("- cutoffs: every one of the 9 definitions adds up to the same trials and conversions.")
c = checks.parts_sum_to_total(week.sessions, chk.sessions_direct, tolerance=0)
print(f"- sessions: {c['summary']}")
assert c["ok"]
print(f"- joins: {chk.trials_kept:,} trials before, {chk.rows_after_sessions_join:,} after sessions, {chk.rows_after_users_join:,} after users.")
print(f"- open trials: kept {chk.trials_kept:,} of {chk.all_trials:,}, left out {chk.trials_left_out_open:,}; {chk.kept_without_outcome} kept without an outcome.")
print(f"- earliest cancellation is on trial day {chk.earliest_cancel_trial_day}.")
print("- " + checks.date_boundaries(pd.DataFrame({"trial start": [chk.first_start, chk.last_start]}), "trial start")["summary"])
