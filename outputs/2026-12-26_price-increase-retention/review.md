# Review: Did the March 2026 price increase hurt retention, and for whom?

**Verdict:** Think on it

The churn numbers hold under every check. The revenue case for a rollback rests on an assumption the data cannot test, and the work stated it too strongly.

## Findings
1. **Reasoning: the revenue projection assumes $10 brings back the old churn, and the chart title states the result as fact** (analysis.py, revenue projection; charts/revenue_at_10_vs_12.png)
   Why it matters: nobody has been moved back to $10, so a rollback could cost $2 a month per customer and win back less than assumed.
   Fix: put the condition in the title, add the month at which $10 pulls ahead, and show how much of the churn rise must be won back (small change). Testing the assumption itself needs an experiment (rework).
   Changed after the review: title and pull-ahead month added. The assumption itself remains untested.
2. **Reasoning: churn had already risen before the price changed, and nobody knows why** (query_monthly_churn_by_plan.csv, September to October 2025)
   Why it matters: monthly-plan churn went from 0.75% in August 2025 to 2.19% in October 2025, five months before the increase. A second unexplained cause could also be part of the later rise.
   Fix: find out what changed in autumn 2025 (rework). Not fixed.
3. **Mechanics: dollar signs in two charts were drawn as math symbols, which garbled the text** (analysis.py, charts)
   Why it matters: the reader could not read the prices.
   Fix: escape the dollar signs (small change).
   Changed after the review: fixed.

## Corrected after the first version of the brief
- The brief said the increase "has paid off so far". It now separates the price (20.0 of the 30.4 points of revenue growth) from more payments (10.4 points).
- The 90-day result for new customers moved into the takeaways.
- Customers who join and leave in the same calendar month are now named as missing from the churn rate.

## Checked
- Same-month leavers: 20 of 1,601 starts after the increase and 8 of 2,040 before are not in the churn rate, which is slightly understated.
- Saved results: the six main query results match a second run on the database exactly. Two queries added later were run once, and their payments add up to the matched totals.
- Joins: subscriptions to users kept 30,747 of 30,747 rows, and payments to subscriptions kept 144,065 of 144,065.
- Totals: tenure, country and device groups each add up exactly to the overall counts, in every period and on both plans.
- Denominators: churn is divided by paid subscriptions active at the start of each month; free plans are left out.
- Prices: every monthly payment was $10 before March 2026 and $12 from then on.
- Dates: September 2026 is partial and left out; 1,306 recent starts whose 90 days are still open are left out of the new-customer comparison.
- Trials: no subscription that came from a trial is in the churn figures through August 2026.
- Other cuts: the rise in monthly-plan churn stays between 2.77 and 3.42 percentage points without the September 2025 batch, without August 2026, at a constant tenure mix, and with different months compared.
- Revenue projection: comparing October to February with April to August gives the same winners and losers over 24 months as the main comparison.

## Not checked
- Whether going back to $10, or part way to $11, would bring churn back down. No customer has been offered either.
- What caused the step up in churn in autumn 2025, before the price changed.
- Why customers left. The data has no cancellation reasons.
- Whether monthly customers moved to the annual plan. Each user has one subscription, so plan changes are not recorded and could appear as churn or not at all.
- How many customers would have joined without the increase, so its full effect on revenue is not known.
- Whether other changes landed at the same time as the price, such as product, content or competitor moves.
