# Frame: Did the March 2026 price increase hurt retention, and for whom?

## Question
Did the March 2026 price increase hurt retention, and for whom?
Measurable: did the monthly churn rate of monthly-plan subscribers rise after the price went from $10 to $12 on 2026-03-01, compared with the six months before, the same months a year earlier, and annual subscribers whose price did not change, and which groups (tenure, country, device) carry the rise?

## Decision
Whether to roll back part of the increase for some customers.

## Audience
The head of growth.

## What would change the decision
A rise in monthly-plan churn that annual subscribers do not share, concentrated in a group that can be targeted and large enough to outweigh the extra $2 a month, supports a partial rollback for that group.
No rise beyond annual, a rise spread evenly over all groups, or one the extra revenue more than covers, supports keeping the price as it is.

## Tables likely involved
- subscriptions: plan, start and end dates, which give churn and tenure
- users: country and device, to find who is affected
- payments: confirms who paid which price and what the increase brought in

## Quirks that apply
- Monthly price change: this is the event being studied; monthly went from $10 to $12 on 2026-03-01.
- Price change hit everyone at once: no customers were left on the old price, so there is no untouched monthly group; annual ($100 throughout) is the only comparison group.
- September 2025 spike: 3,377 subscriptions started on 2025-09-17, which puts a large young cohort in the months just before the increase.
- Free plans never end: free subscriptions are left out of churn.
- Future end dates: a subscription scheduled to end after 2026-09-24 is still active.
- Future start dates: subscriptions starting after 2026-09-24 are left out.
- Trials mature late: trials launched on 2026-08-01, so some subscriptions starting from mid August came through a trial and may behave differently.
- Partial month: September 2026 ends on the 24th and is left out of monthly rates.
