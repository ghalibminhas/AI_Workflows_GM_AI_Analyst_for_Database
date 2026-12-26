# Frame: Do day-one bingers convert worse than steady trial users?

## Question
Do trial users who binge on day one and then go quiet convert worse than steady users?

Measurable: among trials that had run their full 14 days by 2026-09-24, how does the trial-to-paid conversion rate of users whose first-week activity was concentrated on day one compare with users who spread similar activity over the week?

## Decision
Whether the onboarding emails should push trial users to spread their first week out.

## Audience
The head of growth

## What would change the decision
For pushing the spread: steady users convert clearly better than day-one bingers with the same amount of first-week activity, and the gap holds among users who had not canceled during that week.
Against it: the gap disappears once the amount of activity is matched, or exists only because users who cancel early stop using the app.

## Tables likely involved
- trials: start, end, outcome and cancellation time of each trial
- sessions: which days of the first week each trial user was active, and how much
- users: country and device, to check the gap is not a difference in who the users are

## Quirks that apply
- Trials mature late: only trials whose 14 days ended by 2026-09-24 count; running trials are left out, not counted as failures.
- Timestamps everywhere: trial starts carry a time of day and sessions do not, so trial days are counted on dates.
