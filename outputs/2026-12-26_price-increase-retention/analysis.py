"""Did the March 2026 price increase hurt retention, and for whom?

Starts from the saved results of the queries in sql/ and writes tables to data/ and charts to charts/.
Before = September 2025 to February 2026, after = March to August 2026, year earlier = March to August 2025.
"""

import sys
from pathlib import Path

import pandas as pd

RUN = Path(__file__).resolve().parent
sys.path.insert(0, str(RUN.parents[1]))
from helpers.charts import bar, line, save  # noqa: E402
from helpers.checks import date_boundaries, parts_sum_to_total  # noqa: E402

BANDS = ["under 6 months", "6 to 12 months", "12 to 24 months", "over 24 months"]
SOURCE = "Source: Beam subscriptions, monthly plan. Data to 2026-09-24."


def q(name):
    return pd.read_csv(RUN / "data" / f"query_{name}.csv")


def out(df, name):
    df.to_csv(RUN / "data" / f"{name}.csv", index=False)


plan, seg, mt = q("monthly_churn_by_plan"), q("churn_by_segment"), q("churn_by_month_and_tenure")
early, rev, now, chk = q("early_churn_by_price"), q("monthly_plan_revenue"), q("active_now_by_tenure"), q("checks").iloc[0]
seg["rate"] = seg.churned / seg.active_at_start

# ---------- Checks ----------
print("CHECKS")
for (period, pl, kind), g in seg[seg.segment_type != "all"].groupby(["period", "plan", "segment_type"]):
    tot = seg[(seg.period == period) & (seg.plan == pl) & (seg.segment_type == "all")].iloc[0]
    for col in ("active_at_start", "churned"):
        r = parts_sum_to_total(g[col], int(tot[col]), tolerance=0)
        assert r["ok"], (period, pl, kind, col, r["summary"])
print("- Tenure, country and device each add up exactly to the totals, for every period and plan.")
windows = {"year_earlier": ("2025-03-01", "2025-08-01"), "before": ("2025-09-01", "2026-02-01"), "after": ("2026-03-01", "2026-08-01")}
for period, (a, b) in windows.items():
    for pl in ("monthly", "annual"):
        m = plan[(plan.plan == pl) & plan.month.between(a, b)]
        tot = seg[(seg.period == period) & (seg.plan == pl) & (seg.segment_type == "all")].iloc[0]
        assert m.active_at_start.sum() == tot.active_at_start and m.churned.sum() == tot.churned
print("- The month-by-month query and the segment query give the same totals.")
t = mt.groupby("month")[["active_at_start", "churned"]].sum()
p = plan[(plan.plan == "monthly") & (plan.month >= "2025-09-01")].set_index("month")[["active_at_start", "churned"]]
assert (t == p).all().all()
print("- Tenure bands add up to the monthly-plan total in every month.")
assert chk.subs_rows == chk.subs_users_rows and chk.payments_rows == chk.payments_subs_rows
print(f"- Joins: subscriptions to users kept {chk.subs_users_rows:,} of {chk.subs_rows:,} rows; payments to subscriptions kept {chk.payments_subs_rows:,} of {chk.payments_rows:,}.")
assert (rev.min_amount == rev.max_amount).all() and (rev.revenue_usd == rev.payments * rev.min_amount).all()
print("- Every monthly payment was $10 before March 2026 and $12 from March 2026.")
print("- " + date_boundaries(pd.DataFrame({"payment_date": [chk.first_payment, chk.last_payment]}), "payment_date")["summary"] + " September 2026 is left out.")
print(f"- {chk.open_90d_left_out:,} recent monthly starts were left out of the 90-day comparison because their 90 days are still open.")
print(f"- {chk.trial_subs_in_churn_base} subscriptions from trials are in the churn base through August 2026.")


# ---------- Headline ----------
def rate(period, pl="monthly", kind="all", s="all"):
    r = seg[(seg.period == period) & (seg.plan == pl) & (seg.segment_type == kind) & (seg.segment == s)].iloc[0]
    return r.rate, r.active_at_start, r.churned


def diff_ci(p1, n1, p0, n0):
    se = (p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0) ** 0.5
    return (p1 - p0) * 100, (p1 - p0 - 1.96 * se) * 100, (p1 - p0 + 1.96 * se) * 100


rows = []
for pl in ("monthly", "annual"):
    y, b, a = rate("year_earlier", pl), rate("before", pl), rate("after", pl)
    d, lo, hi = diff_ci(a[0], a[1], b[0], b[1])
    rows.append(dict(plan=pl, year_earlier_pct=y[0] * 100, before_pct=b[0] * 100, after_pct=a[0] * 100,
                     change_pp=d, change_low_pp=lo, change_high_pp=hi, change_relative_pct=(a[0] / b[0] - 1) * 100))
head = pd.DataFrame(rows).round(2)
out(head, "headline")
print("\nHEADLINE: average monthly churn\n" + head.to_string(index=False))

# ---------- By segment ----------
rows = []
for kind, names in (("tenure", BANDS), ("country", ["US", "EU", "India", "Rest"]), ("device", ["iOS", "Android", "Web"])):
    for s in names:
        b, a = rate("before", kind=kind, s=s), rate("after", kind=kind, s=s)
        ab, aa = rate("before", "annual", kind, s), rate("after", "annual", kind, s)
        d, lo, hi = diff_ci(a[0], a[1], b[0], b[1])
        rows.append(dict(segment_type=kind, segment=s, before_pct=b[0] * 100, after_pct=a[0] * 100, change_pp=d, change_low_pp=lo,
                         change_high_pp=hi, times=a[0] / b[0], annual_change_pp=(aa[0] - ab[0]) * 100, extra_ended=a[2] - b[0] * a[1]))
by = pd.DataFrame(rows)
ten = by[by.segment_type == "tenure"]
by.loc[ten.index, "share_of_extra_pct"] = ten.extra_ended / ten.extra_ended.sum() * 100
by = by.round(2)
out(by, "churn_by_group")
print("\nBY GROUP, monthly plan\n" + by.to_string(index=False))
print(f"Extra subscriptions ended, summed over tenure bands: {ten.extra_ended.sum():,.0f} of {rate('after')[2]:,} that ended.")

# ---------- Is it something else? ----------
b_mix = seg[(seg.period == "before") & (seg.plan == "monthly") & (seg.segment_type == "tenure")].set_index("segment")
a_rate = seg[(seg.period == "after") & (seg.plan == "monthly") & (seg.segment_type == "tenure")].set_index("segment").rate
std = (a_rate * b_mix.active_at_start).sum() / b_mix.active_at_start.sum()
mt["period"] = mt.month.ge("2026-03-01").map({True: "after", False: "before"})
g = mt.groupby("period")[["active_at_start", "churned", "batch_active", "batch_churned"]].sum()
nob = (g.churned - g.batch_churned) / (g.active_at_start - g.batch_active)
m = plan[plan.plan == "monthly"].set_index("month")
m["rate_pct"] = m.churned / m.active_at_start * 100
steady, late = m.loc["2025-10-01":"2026-02-01"], m.loc["2026-04-01":"2026-08-01"]
noaug = m.loc["2026-03-01":"2026-07-01"]
rob = pd.DataFrame([
    ("All subscriptions", rate("before")[0], rate("after")[0]),
    ("After period at the before-period tenure mix", rate("before")[0], std),
    ("Without the 2025-09-17 batch", nob["before"], nob["after"]),
    ("October to February against April to August", steady.churned.sum() / steady.active_at_start.sum(), late.churned.sum() / late.active_at_start.sum()),
    ("Without August 2026", rate("before")[0], noaug.churned.sum() / noaug.active_at_start.sum()),
], columns=["cut", "before_pct", "after_pct"])
rob[["before_pct", "after_pct"]] *= 100
rob["change_pp"] = rob.after_pct - rob.before_pct
rob = rob.round(2)
out(rob, "robustness")
print("\nDOES IT SURVIVE OTHER CUTS?\n" + rob.to_string(index=False))
print("Monthly churn by month, %: " + ", ".join(f"{i[:7]} {v:.2f}" for i, v in m.rate_pct.loc["2025-03-01":].items()))

# ---------- New customers ----------
early["ended_90d_pct"] = early.ended_90d / early.joined * 100
early["ended_90d_pct_without_batch"] = (early.ended_90d - early.batch_ended_90d) / (early.joined - early.batch_joined) * 100
early = early.round(2)
out(early, "early_churn")
print("\nENDED WITHIN 90 DAYS OF JOINING\n" + early[["join_group", "joined", "ended_90d", "ended_90d_pct", "ended_90d_pct_without_batch"]].to_string(index=False))

# ---------- Money ----------
rev["period"] = rev.month.ge("2026-03-01").map({True: "after", False: "before"})
money = rev.groupby("period")[["payments", "revenue_usd"]].sum()
ch = money.loc["after"] / money.loc["before"] - 1
print(f"\nREVENUE, monthly plan, six months: ${money.revenue_usd['before']:,.0f} before, ${money.revenue_usd['after']:,.0f} after ({ch.revenue_usd:+.1%} relative); payments {money.payments['before']:,} to {money.payments['after']:,} ({ch.payments:+.1%} relative)")

# How much of the revenue rise is the price itself, and who made the extra payments
grp, same = q("payments_by_start_group"), q("same_month_leavers").set_index("period")
for per in ("before", "after"):
    r = parts_sum_to_total(grp[grp.period == per].payments, int(money.payments[per]), tolerance=0)
    assert r["ok"], r["summary"]
at_same_payments = money.payments["before"] * 12
split = pd.DataFrame([
    ("Revenue before", money.revenue_usd["before"], None),
    ("Added by the price, at the same number of payments", at_same_payments - money.revenue_usd["before"], (at_same_payments / money.revenue_usd["before"] - 1) * 100),
    ("Added by more payments", money.revenue_usd["after"] - at_same_payments, (money.revenue_usd["after"] - at_same_payments) / money.revenue_usd["before"] * 100),
    ("Revenue after", money.revenue_usd["after"], ch.revenue_usd * 100),
], columns=["part", "usd", "pct_of_before"]).round(1)
out(split, "revenue_split")
print("\nWHERE THE REVENUE RISE CAME FROM\n" + split.to_string(index=False))
pg = grp.pivot(index="start_group", columns="period", values="payments").fillna(0).astype(int)
pg["change"] = pg.after - pg.before
out(pg[["before", "after", "change"]].reset_index(), "payments_change_by_group")
print(pg[["before", "after", "change"]].to_string())
print("Started and ended in the same month, not in the churn rate: "
      + "; ".join(f"{per} {same.ended_same_month[per]} of {same.started[per]:,} starts" for per in ("before", "after")))

B = {s: rate("before", kind="tenure", s=s)[0] for s in BANDS}
A = {s: rate("after", kind="tenure", s=s)[0] for s in BANDS}
START = dict(zip(BANDS, (0, 6, 12, 24)))


def band_at(age):
    return BANDS[0] if age < 6 else BANDS[1] if age < 12 else BANDS[2] if age < 24 else BANDS[3]


def revenue(price, churn, age, months):
    """Expected payments from one subscriber, one a month, moving through the tenure bands as they age."""
    alive = total = 1.0
    total = 0.0
    for k in range(months):
        total += alive * price
        alive *= 1 - churn[band_at(age + k)]
    return total


rows = []
for s in BANDS:
    r = dict(tenure=s, active_now=int(now.set_index("tenure").active[s]))
    for h in (12, 24):
        lo, hi = revenue(10, B, START[s], h), revenue(12, A, START[s], h)
        r.update({f"at_10_{h}m": lo, f"at_12_{h}m": hi, f"gain_from_10_{h}m": lo - hi, f"gain_from_10_{h}m_pct": (lo / hi - 1) * 100})
    # Share of the extra churn a rollback must win back for $10 to earn as much as $12 over 24 months
    need = next((k / 100 for k in range(101) if revenue(10, {x: A[x] - (A[x] - B[x]) * k / 100 for x in BANDS}, START[s], 24) >= hi), None)
    r["break_even_share_24m_pct"] = None if need is None else need * 100
    # First month in which total revenue at $10 passes total revenue at $12
    r["month_10_pulls_ahead"] = next((k for k in range(1, 61) if revenue(10, B, START[s], k) > revenue(12, A, START[s], k)), None)
    rows.append(r)
proj = pd.DataFrame(rows).round(2)
out(proj, "revenue_projection")
print("\nEXPECTED REVENUE PER SUBSCRIBER, $ (assumes $10 brings back the before-period churn)\n" + proj.to_string(index=False))

target = proj[proj.tenure != "12 to 24 months"]
size = pd.DataFrame([dict(group="first year and over two years", active_now=target.active_now.sum(), monthly_cost_usd=target.active_now.sum() * 2),
                     dict(group="all monthly subscribers", active_now=proj.active_now.sum(), monthly_cost_usd=proj.active_now.sum() * 2)])
out(size, "rollback_size")
print("\nSIZE OF A ROLLBACK TO $10, one payment a month\n" + size.to_string(index=False))

# ---------- Charts ----------
C = RUN / "charts"
x = pd.to_datetime(plan[plan.plan == "monthly"].month)
series = {k: (d.churned / d.active_at_start * 100).tolist() for k, d in plan.groupby("plan")}
fig = line(x, {"Monthly": series["monthly"], "Annual": series["annual"]}, "Monthly-plan churn doubled a month after the increase; annual did not move",
           highlight="Monthly", ylabel="Subscriptions ended in the month, %", source=SOURCE.replace("monthly plan", "paid plans"))
ax = fig.axes[0]
ax.axvline(pd.Timestamp("2026-03-01"), color="#333333", linewidth=1, linestyle="--")
ax.annotate(r"\$10 to \$12", xy=(pd.Timestamp("2026-03-01"), ax.get_ylim()[1]), xytext=(-5, -5), textcoords="offset points", ha="right", va="top", color="#333333")
ax.set_ylim(bottom=0)
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, C / "churn_by_plan.png")

fig = bar(BANDS, by[by.segment_type == "tenure"].change_pp, "Churn rose most in the first year and after two years",
          highlight=[BANDS[0], BANDS[1], BANDS[3]], ylabel="Rise in average monthly churn, percentage points", source=SOURCE)
for txt, v in zip(fig.axes[0].texts, by[by.segment_type == "tenure"].change_pp):
    txt.set_text(f"+{v:.1f}")
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, C / "churn_rise_by_tenure.png")

vals = proj.gain_from_10_24m_pct
fig = bar(BANDS, vals, "If the old churn returned, \\$10 would earn more than \\$12 over two years,\nexcept from customers in their second year",
          highlight=[s for s, v in zip(BANDS, vals) if v > 0], ylabel=r"Revenue per subscriber at \$10 against \$12, %",
          source="Projection from churn before and after the increase. Assumes \\$10 fully restores the earlier churn.")
for txt, v in zip(fig.axes[0].texts, vals):
    txt.set_text(f"{v:+.0f}%")
fig.axes[0].axhline(0, color="#333333", linewidth=0.8)
fig.tight_layout(rect=(0, 0.04, 1, 1))
save(fig, C / "revenue_at_10_vs_12.png")
