"""Review checks: saved results against the database, and how far the revenue result depends on its assumptions."""
import hashlib
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
DB = {  # hash returned by the database when each query was run again
    "monthly_churn_by_plan": "094b499d82dbb35cf95817032438e2b8",
    "churn_by_segment": "0ef932cb9ade76a6b5f786ae7a4b6cf7",
    "churn_by_month_and_tenure": "a58cf9336ef53b9b3a6030878dc8b83a",
    "active_now_by_tenure": "3e27d6db52b9782537587cd6b8fcd673",
    "early_churn_by_price": "d9e0dc9065eb61d5c72077b88b064a34",
    "monthly_plan_revenue": "a15f7539e73fd3ee0348140ff213acc8",
    "payments_by_start_group": "982744af705bbb314d01390f2ba4bb78",
    "same_month_leavers": "44c1b9ab9e6df029e9c49a585c666a80",
}
for name, h in DB.items():
    lines = (RUN / "data" / f"query_{name}.csv").read_text(encoding="utf-8").splitlines()[1:]
    mine = hashlib.md5("|".join(sorted(l for l in lines if l)).encode()).hexdigest()
    print(f"{name}: {'matches the database' if mine == h else 'DIFFERS'} ({len(lines)} rows)")

BANDS = ["under 6 months", "6 to 12 months", "12 to 24 months", "over 24 months"]
START = dict(zip(BANDS, (0, 6, 12, 24)))
mt = pd.read_csv(RUN / "data" / "query_churn_by_month_and_tenure.csv")


def rates(a, b):
    g = mt[mt.month.between(a, b)].groupby("tenure")[["churned", "active_at_start"]].sum()
    return (g.churned / g.active_at_start).to_dict()


def revenue(price, churn, age, months):
    alive, total = 1.0, 0.0
    for k in range(months):
        a = age + k
        total += alive * price
        alive *= 1 - churn[BANDS[0] if a < 6 else BANDS[1] if a < 12 else BANDS[2] if a < 24 else BANDS[3]]
    return total


rows = []
for label, b, a in (("six months each side", rates("2025-09-01", "2026-02-01"), rates("2026-03-01", "2026-08-01")),
                    ("Oct-Feb against Apr-Aug", rates("2025-10-01", "2026-02-01"), rates("2026-04-01", "2026-08-01"))):
    for s in BANDS:
        r = dict(windows=label, tenure=s, before_pct=b[s] * 100, after_pct=a[s] * 100)
        for h in (12, 24):
            r[f"gain_at_10_{h}m_pct"] = (revenue(10, b, START[s], h) / revenue(12, a, START[s], h) - 1) * 100
        r["first_month_10_is_ahead"] = next((h for h in range(1, 61) if revenue(10, b, START[s], h) > revenue(12, a, START[s], h)), None)
        rows.append(r)
d = pd.DataFrame(rows).round(2)
d.to_csv(RUN / "data" / "review_projection_windows.csv", index=False)
print(d.to_string(index=False))

# ---------- Second review: figures from review_checks.sql ----------
import sys  # noqa: E402

sys.path.insert(0, str(RUN.parents[1]))
from helpers.checks import parts_sum_to_total  # noqa: E402

trial, young, target_all = 590, 1575, 3887
print(f"\nFrom trials: {trial} of {young:,} active customers under 6 months ({trial / young:.1%}); "
      f"without them the two groups hold {target_all - trial:,} customers, ${(target_all - trial) * 2:,} a month")
print(f"April leavers who joined at $10: 32 never paid $12, 104 paid once ({104 / 282:.1%}), 146 paid twice ({146 / 282:.1%}).",
      parts_sum_to_total([32, 104, 146], 282, tolerance=0)["summary"])
l12, l10, l0 = [65, 281, 299, 270, 232, 335], [66, 16, 19, 15, 6, 3], [15, 16, 19, 27, 16, 17]
total = sum([146, 313, 337, 312, 254, 355])
print(f"March to August leavers whose last payment was $12: {sum(l12):,} of {total:,} ({sum(l12) / total:.1%}).",
      parts_sum_to_total([sum(l12), sum(l10), sum(l0)], total, tolerance=0)["summary"])
b, a = 581 / 29602, 1587 / 31805
print(f"Churn without subscriptions that never paid: {b:.2%} to {a:.2%}, {(a - b) * 100:+.2f} points")
proj = pd.read_csv(RUN / "data" / "revenue_projection.csv").set_index("tenure").break_even_share_24m_pct
grp = pd.read_csv(RUN / "data" / "churn_by_group.csv").set_index("segment")
for s in ("under 6 months", "6 to 12 months", "over 24 months"):
    target = grp.after_pct[s] - proj[s] / 100 * grp.change_pp[s]
    print(f"Churn at $10 that breaks even over two years, {s}: {target:.1f}% a month (now {grp.after_pct[s]:.2f}%)")
