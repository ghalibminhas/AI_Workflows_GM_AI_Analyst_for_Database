# Review: Did the March 2026 price increase hurt retention, and for whom?

**Verdict:** Think on it

The numbers hold, and every saved result matches the database. But the brief recommends a price test for a group that includes many customers it has no churn evidence on, explains the April jump in a way the payment dates do not support, and does not say what test result would count as success. This is the second review; it replaces the first, whose open points are carried below.

## Findings
1. **Reasoning: 590 of the 1,575 customers under 6 months (37.5%) came through a trial, and none of them are in the churn figures** (brief.md, first recommendation; `query_active_now_by_tenure.csv`)
   Why it matters: trials began in August 2026, so nobody knows yet whether these customers react to $12 like earlier ones. The size and cost of the rollback (3,887 customers, $7,774 a month) include them. Without them it is 3,297 customers and $6,594 a month.
   Fix: name the 590 in the brief, give both sizes, and measure trial and non-trial customers separately in the test (small change).
   Changed after the review: done in the first recommendation, and added to Not verified.
2. **Reasoning: the brief says customers left when their first paid $12 month ran out, but the payment dates do not show that** (brief.md, first Analysis section)
   Why it matters: of the April leavers who had joined at $10, 36.9% had paid $12 once and 51.8% had paid it twice. Leavers since March ended a median of 15 to 23 days after their last payment, not 30. A wrong story about when people decide to leave could lead to a badly timed offer.
   Fix: remove the explanation and state only what is known: 86.3% of leavers since March had last paid $12 (small change).
   Changed after the review: the explanation is gone, and the brief says the reason for the timing is not known.
3. **Reasoning: the test has no measurable pass mark** (brief.md, third recommendation)
   Why it matters: "undo about 49% of the churn rise" cannot be read off a test result. Put as churn at $10, break-even over two years is about 5.7% a month for customers under 6 months, 5.1% at 6 to 12 months and 2.0% over 24 months.
   Fix: state these rates next to the percentages (small change).
   Changed after the review: the rates are in the third recommendation.

## Checked
- Script: runs clean, and the rerun changed none of its saved tables or charts.
- Saved results: all nine queries were run again on the database and every result matches its file.
- Joins: subscriptions to users kept 30,747 of 30,747 rows, and payments to subscriptions kept 144,065 of 144,065. No user has two trials, so the trial join adds no rows.
- Totals: tenure, country and device groups each add up exactly to the overall counts, in every period and on both plans.
- Denominators: churn is divided by paid subscriptions active at the start of each month; free plans are left out.
- Prices: every monthly payment was $10 before March 2026 and $12 from then on.
- Who left: 1,482 of the 1,717 monthly customers who left from March to August 2026 (86.3%) had last paid $12.
- Dates: September 2026 is partial and left out; 1,306 recent starts whose 90 days are still open are left out of the new-customer comparison.
- Same-month leavers: 20 of 1,601 starts after the increase and 8 of 2,040 before are not in the churn rate, which is slightly understated.
- Never paid: subscriptions from the September 2025 batch that never made a payment are in the churn base. Without them churn goes from 1.96% to 4.99%, the same rise of 3.03 percentage points.
- Other cuts: the rise stays between 2.77 and 3.42 percentage points without the September 2025 batch, without August 2026, at a constant tenure mix, and with different months compared.
- Revenue projection: comparing October to February with April to August gives the same winners and losers over 24 months.

## Not checked
- Whether going back to $10, or part way to $11, would bring churn back down. No customer has been offered either, and the revenue case depends on it.
- What caused the step up in churn in autumn 2025, before the price changed. The same cause could be part of the later rise.
- Whether customers who came through a trial react to the price like earlier ones.
- Why customers left. The data has no cancellation reasons.
- Whether monthly customers moved to the annual plan. Plan changes are not recorded, and could appear as churn or not at all.
- How many customers would have joined without the increase, so its full effect on revenue is not known.
- Whether other changes landed at the same time as the price, such as product, content or competitor moves.
