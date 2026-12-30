# Nifty 50 spot · Which combination held up?

**The best of the three frozen combinations was the 6R pair.** Trade confirmed 13-bar breakouts in either direction and failed upside breaks of 25-bar ranges short. The first signal wins. The pair produced **+108.76R in 241 simulated entries**, including **+10.57R on 72 entries in 2025–2026**. The comparison uses only the Nifty 50 index. One R is the original entry-to-stop distance. No derivative prices or rupee returns are assumed.

[Read the exact rules](rules.md) · [All 96 months](calendar.md) · [All 241 entries](ledger.md) · [Downloadable report](nifty-spot.html)

![Cumulative R for the 6R pair, with the later years shaded](equity.svg)

## How much of the result survived?

| Frozen combination | 2019–24 | 2025–26 | Full R | Trades | Win rate | Max drawdown |
|---|---:|---:|---:|---:|---:|---:|
| 6R pair | +98.19 | +10.57 | +108.76 | 241 | 47.3% | 11.64R |
| Stability pair | +97.89 | +8.25 | +106.15 | 276 | 46.0% | 11.58R |
| All three stability choices | +89.44 | +1.81 | +91.26 | 338 | 42.3% | 13.85R |

The 6R pair had 114 wins and 127 losses. It averaged 2.51 entries and 1.19 wins per month, including nine inactive months. Of the 96 calendar months, 46 finished positive and 41 negative. The longest winning and losing runs were both six. Mean win was +1.95R, mean loss −0.89R, realized reward per unit lost 2.18 and R-based profit factor 1.96. Of 241 exits, 11 hit 6R, 101 stopped and 129 reached 15:20. An intended reward of six times risk rarely materialized in full.

The consistency selection used a 3R body-based breakout and the same 6R failed break. The third combination added an aligned range bounce. Independent strategies often compete for the same date. Combined totals enforce one trade per day.

## How to read the uncertainty

The average dropped from +0.58R per trade in development to +0.15R in the last two years. Those 72 trades had a 41.7% win rate, 1.28 profit factor and a three-month block resampling interval of −14.54R to +36.42R. Removing one best outcome left +4.57R. Removing the best three left −7.43R. A two-point stress left +7.03R and five points left +1.72R in that period. These point deductions test sensitivity. The supplied ₹60 round-trip charge belongs to one options lot. It cannot be applied to spot R without option prices and an execution rule.

The settings were frozen in commit 5916464 before the index validation replay. Earlier related research already used overlapping dates. Selection from 25,893 active configurations also increases the risk of a lucky result. The intervals do not adjust for that search. The eight-year sum is descriptive. [Yearly reselection](walk.md) is a stronger check on selection timing, but still reuses historical data.

## What the six investigations found

1. **Push size.** Both selected entries worked without a required preceding push. For the failed short, insisting on 2.5 ATR reduced development entries from 97 to 42 and R from +62.68 to +21.42. For the confirmed break it reduced entries from 74 to 15 and R from +36.10 to +2.04. Keep ATR for scaling the box and stop.
2. **Automatic price clusters.** In the same two comparisons the densest high/low groups produced −3.64R and +9.42R, respectively. The stricter clustering rule left only 27 and 28 entries. That small sample limits any claim that clustering generally fails.
3. **Previous sessions.** A rolling window can straddle the previous trading day. In the 6R pair, 49 entries came from boxes already complete at 09:15. They contributed +36.07R. The other 192 contributed +72.69R. A prior-session box is a reference only. There is no overnight position.
4. **Candle bodies versus wicks.** Holding other parameters fixed, the two body variants returned +26.61R and +32.61R during development. Full wicks produced +62.68R and +36.10R. The body-based confirmed breakout with a 3R target remained a credible alternative in the stability ranking.
5. **Independent setups.** In the later two years the short failed break contributed +2.21R alone, the 6R confirmed breakout +7.14R alone and the stability range bounce −14.11R alone. The opposite-direction range alternative made +11.03R but lost 15 consecutive times in those two years and 18 across the full period. [Inspect every family and overlap-adjusted mix](diagnostics.md).
6. **Visual review.** The [eight charts](charts.md) show the first win and loss for each stability selection and the 6R breakout alternative. The same pattern can produce a continuation or a quick reversal. Inspect the box before the entry and the subsequent failure separately.

## Improvement tests

- The 6R pair's 109 pre-noon trades produced +84.55R, including +13.11R in the last two years. The 132 later trades produced +24.21R, including −2.54R in those years. A morning-only rule improved recent results and sacrificed full-period R. This split was explored after selection.
- A 3R target reduced full-period R to +92.56 but improved the last two years to +15.03R and still earned +6.03R without the best three outcomes. Moving the stop to entry after 1R raised full R to +115.53 and lowered drawdown to 9.69R, yet the later result fell to +6.38R. Neither change is independently validated.
- The most useful forward comparison is the same entries with a 3R versus 6R target, recording morning and afternoon separately. Keep the original rules fixed for the next unseen sample. [All 12 exit comparisons](exits.md).

## Audit trail

- [Selection plan](plan.md) and [six frozen settings](frozen.json)
- [Detection and execution details](method.md)
- [Matched parameter changes](parameters.md) and [complete development grid](development-grid.tsv)
- [Streaks, stress tests, time splits and resampling](diagnostics.md)
- [Year-by-year forward check](walk.md)
