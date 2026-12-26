# Did the March 2026 price increase hurt retention, and for whom?

For the head of growth · Data to 2026-09-24 · Review verdict: Think on it

## Objective
On 2026-03-01 the monthly plan went from $10 to $12 for every subscriber at once. This brief asks whether that hurt retention and which customers it affected, to inform whether to roll back part of the increase for some of them.

## Key Takeaways
- **Yes, retention fell sharply on the monthly plan.** Average monthly churn went from 2.22% in the six months before the increase to 5.25% in the six months after, up 3.03 percentage points. Annual customers, whose price did not change, stayed level (0.52% before, 0.51% after).
- **It hit new customers hardest, and also those with more than two years.** Of customers who joined at $12, 24.6% left within 90 days, against 8.1% of those who joined at $10. Monthly churn rose 4.7 percentage points for customers under 6 months, 4.6 at 6 to 12 months and 2.9 over 24 months, but only 0.8 for customers in their second year.
- **Revenue is up, but that does not show the increase will pay off.** Monthly-plan revenue was 30.4% higher in the six months after than in the six months before. The higher price accounts for 20.0 points of that, and the rest came from a larger number of payments. If $10 fully restored the earlier churn, it would overtake $12 after 10 to 15 months in the three hardest-hit groups.

## Recommendations
- **Test $10 before rolling it back.** Offer it to a random part of two groups, first-year customers and those over 24 months, and keep the rest at $12. Together they are 3,887 of the 5,584 monthly subscribers active today, and moving all of them to $10 would cost about $7,774 a month at first, against $11,168 for everyone. That includes 590 customers under 6 months who came through a free trial. Trials only began in August 2026, so there is no churn evidence on them yet: measure them separately. Without them it is 3,297 customers and $6,594 a month.
- **Keep $12 for customers in their second year.** Their churn barely moved, and $12 earns more from them over two years even if $10 fully restored the earlier churn.
- **Roll back only if the test wins back enough churn.** To earn more than $12 over two years, $10 has to undo about 49% of the churn rise for customers under 6 months, 64% at 6 to 12 months and 61% over 24 months. In practice, monthly churn at $10 has to be about 5.7% or lower for customers under 6 months (8.01% now), 5.1% at 6 to 12 months (7.98% now) and 2.0% over 24 months (3.77% now). Above that, keep $12.

## Analysis

### Monthly-plan churn doubled one month after the increase, while annual churn stayed level
![Line chart of monthly churn by plan, January 2025 to August 2026](charts/churn_by_plan.png)

Monthly-plan churn was 2.62% in March 2026 and 5.53% in April, and has stayed between 4.84% and 6.57% since. Most of those who left had been charged the new price: 86.3% of the monthly customers who left from March to August had last paid $12. Why the jump came in April rather than March is not known. New customers show the same pattern: 24.6% of those who joined at $12 left within 90 days, against 8.1% of those who joined at $10 from September to November 2025. Churn had also stepped up once before, from 0.75% in August 2025 to 2.19% in October, before the price changed and for reasons we do not know. Tables: `query_monthly_churn_by_plan.csv`, `headline.csv`, `early_churn.csv`.

### Churn rose most for customers in their first year and after two years
![Bar chart of the rise in monthly churn by length of subscription](charts/churn_rise_by_tenure.png)

About 1,023 of the 1,697 cancellations since March are more than the earlier churn rates would have produced. Customers under 6 months account for 33% of them, 6 to 12 months for 34%, over 24 months for 27% and the second year for 6%. The longest-standing customers had the largest relative change: their churn is 4.3 times what it was, from 0.88% to 3.77%. Every country and device was affected, so neither singles out a group to target: the rise was smallest in the US (2.3 points, against 3.3 to 3.6 elsewhere) and on iOS (2.2 points, against 3.5 on Android and 3.6 on Web). The September 2025 signup spike does not explain the result: without that batch the rise is 2.96 points instead of 3.03. Table: `churn_by_group.csv`, `robustness.csv`.

### If the old churn returned, $10 would earn more than $12 over two years, except from second-year customers
![Bar chart of projected two-year revenue per subscriber at $10 against $12](charts/revenue_at_10_vs_12.png)

Over two years, $10 would earn 23% more per customer under 6 months, 11% more at 6 to 12 months and 13% more over 24 months, but 5% less from second-year customers. Revenue so far does not settle the question: of the 30.4% rise, 20.0 points come from the price and 10.4 points from 2,621 more payments, mostly by ordinary customers rather than the one-day signup batches. The two-year figures are a projection, not a result: it assumes $10 brings churn all the way back to its earlier level, which nobody has tested. Over the first 12 months the gap is small for the three hardest-hit groups, from 6% more for customers under 6 months to 3% less over 24 months, so a rollback is a bet on the longer term. Tables: `revenue_projection.csv`, `revenue_split.csv`, `payments_change_by_group.csv`.

## Checks

### Verified
- All nine queries were run again on the database, and every result matches its saved file.
- Joining tables did not duplicate any rows: 30,747 of 30,747 subscriptions and 144,065 of 144,065 payments kept.
- Tenure, country and device groups each add up exactly to the overall counts, in every period and on both plans.
- Churn is divided by paid subscriptions active at the start of each month, with free plans left out.
- Customers who join and leave within the same calendar month are not in the churn rate, so it is slightly understated. The gap is small: 20 of 1,601 starts after the increase, against 8 of 2,040 before.
- Of the 1,717 monthly customers who left from March to August 2026, 1,482 (86.3%) had last paid $12.
- Some customers from the September 2025 batch never made a payment. Without them churn goes from 1.96% to 4.99%, the same rise of 3.03 points.
- Every monthly payment was $10 before March 2026 and $12 from then on.
- September 2026 is a partial month and is left out. So are 1,306 recent starts whose first 90 days are still open.
- No subscription that came from a trial is in the churn figures through August 2026.
- The rise in monthly-plan churn stays between 2.77 and 3.42 points without the September 2025 batch, without August 2026, at a constant mix of tenures, and with different months compared.
- The revenue projection gives the same winners and losers over two years when October to February is compared with April to August.

### Not verified
- Whether going back to $10, or part way to $11, would bring churn back down. No customer has been offered either. The revenue case depends on it.
- What caused the step up in churn in autumn 2025, before the price changed. The same cause could be part of the later rise.
- Whether customers who came through a trial react to the price like earlier ones.
- Why customers left. The data has no cancellation reasons.
- Whether monthly customers moved to the annual plan. Plan changes are not recorded, and could appear as churn or not at all.
- How many customers would have joined without the increase, so its full effect on revenue is not known.
- Whether other changes landed at the same time as the price, such as product, content or competitor moves.

## How this was made
Tables used: subscriptions, users and payments in the Beam database.
Queries are in `outputs/2026-12-26_price-increase-retention/sql/` and the script is `outputs/2026-12-26_price-increase-retention/analysis.py`.
Rerun it with `poetry run python outputs/2026-12-26_price-increase-retention/analysis.py`.
