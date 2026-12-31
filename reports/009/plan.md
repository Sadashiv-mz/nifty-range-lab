# 009 · Failed ceiling returns and failed floor selection

Freeze these comparisons before looking at new splits. Study 008 already examined all eight years. Use the same local Nifty 50 spot data, 2019 through 30 December 2026, with one entry per day and the same costs and timing assumptions.

## Why did short rejections contribute so much?

1. Reproduce study 008's expanded book and keep its accepted signals. Compare ceiling and floor results on the same stop and time rules with fixed 3R, fixed 6R and uncapped exits. Compare midpoint and far-edge exits only on trades that enter in the correct half on each side. Quantify size of winners, exit reasons, concentration, time of day and the incremental contribution from variable targets. Include 2019–24 and 2025–26 separately.
2. As a diagnostic, examine the first one-sided ceiling breach of each active 25-bar range. Compare immediate closes back inside with closes still above the ceiling. Use the same hypothetical short at the next open, stop half a frozen ATR above the breach high, fixed 3R, same risk and time limits. Do not use a future close to classify an outside bar. Keep this separate from the strategy. This observational contrast cannot identify order flow or prove a cause.

## Which failed floors to keep?

Keep study 008's confirmed breakouts, failed-ceiling shorts, targets and simultaneous signal priorities. For failed floors, retain the next-open eligibility check and midpoint exit. Test each of ten binary observations separately, in both directions. No combinations or threshold search. Only completed candles and scheduled time enter these questions.

- Scheduled entry before 12:00 IST.
- Returned inside on the first breach candle.
- Signal candle closes above its open.
- Signal candle closes in the top quarter of its range.
- Signal close is at least 10% of the box width inside the floor.
- Lowest low of the failure reaches at least half a frozen ATR below the floor.
- Room to midpoint from the signal close is at least the risk to the initial stop.
- Four bars immediately before the box moved upward as a group.
- At least three completed floor visits when the box formed.
- Signal close is above the previous complete session close.

Rerun the daily decision after each filter so rejecting an early long can restore another trade. Compare all floors and no floors. Choose the highest combined total R in 2019–24, requiring at least 20 actual floor trades kept and 20 removed versus all floors in training for any filter. Include both unfiltered baselines in selection. Break ties by fewer floor trades then listed order. Apply unchanged to 2025–26 and report all eight years. Also select each January from 2022 using prior years only and compare the joined 2022–26 period with both baselines. Record all tests including losing rules, total R, positive exit rate, closed-trade drawdown, two-point friction stress, three best trades removed and paired monthly block bootstrap intervals. Avoid treating a post-hoc winner as a validated rule.
