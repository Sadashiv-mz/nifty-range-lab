# Research log

## 001 - Before measuring outcomes

Freeze the original [range rules](docs/Nifty-range-guide.md). Use 2019-2024 to study range detection. Set aside 2025-2026 for a later check. Other local research already references these dates, so they cannot be regarded as completely fresh market history. Keep incomplete days out and inspect the number of boxes and opportunities before assessing profitability.

For every subsequent study, record the question, parameters, dates, counts, evidence, limitations and next decision. Keep earlier results when the method changes. Keep broker secrets and market data local.

### Results

[Study 001](reports/001/results.md) used 1,476 full sessions. The push and midpoint tests reduced 10,273 contained candidate windows to 32. Only one box qualified. Its simulated gross result was +13.40 index points, or +0.54R. A single outcome cannot support an estimate of expected return. None of the one-at-a-time variations yielded more than two eligible entries.

## 002 - Separate the shape from the push

[Study 002](reports/002/results.md) kept the same data, evaluation times, 13-candle pause and three confirmed visits. Dropping the push and midpoint filter on the preceding four candles produced 60 boxes and 10 entries. Fourteen boxes formed too late for an entry. Allowing the pause to start at the open produced 69 boxes and 12 entries. These counts do not include a return analysis.

**Next question.** Can a move measured relative to recent volatility identify a strong push without requiring it to be twice the width of the subsequent pause? Assess this separately from carrying boxes into the next session. Record the gap and expiry rules before evaluating any overnight variant. Keep the 2025–2026 strategy results reserved.

## 003 - Index-only selection and chronological check

The [spot study](reports/003/results.md) covers all six requested investigations. Only Nifty 50 index candles enter this run. Freeze commit 5916464 records the selections and [evaluation plan](reports/003/plan.md). The ₹60 round trip applies to a separate one-lot options execution question. No rupee fee was converted into spot points.

Across 1,969 complete dates, 25,893 active configurations and three frozen mixes, the 6R pair generated 241 entries, +108.76R and 11.64R drawdown. Three winners controlled the sign of the final two years. The separate annual reselection exercise earned +34.92R across five years. A 3R target was less dependent on large winners recently. That comparison was exploratory. Preserve the original pair and compare the two targets prospectively, without selecting on the same years again.

## 004 - Fixed 2R longs and variable short targets

[Study 004](reports/004/results.md) replayed the 241 original spot entries and stops. Of 17 fixed short targets, 3R ranked highest by 2019–24 cumulative R divided by maximum drawdown. The 2R long and 3R short combination returned +85.43R across eight years versus +108.76R originally. It retained +4.03R in 2025–26 after removing its three best trades. The later period had already been studied. Treat this as an exploratory alternative for forward comparison.

## 005 - What changed with 2R longs and 6R shorts?

[Study 005](reports/005/results.md) isolates the 6R short row from study 004. It returned +96.92R on 241 entries over 2019–26. Seven shorts that won at 3R became losses. Lowering longs from 6R to 2R cost 11.84R without increasing the number of wins. Keep both short targets for comparison on future sessions because the advantage reversed in 2025–26.

## 006 - Conditions known before entry

[Study 006](reports/006/results.md) used the 241 frozen 2019–26 spot trades. The plan in 4b9a3a2 tested 11 questions with both target assignments. Fixed 6R beat the candidate switches in 2019–24, then trailed 3R in 2025–26. With longs fixed at 2R, annual selection in 2022–26 returned +48.67R versus +61.49R with fixed 6R shorts. A later idea using both setup and pre-box direction returned +99.95R over eight years versus +96.92R. This comparison uses previously inspected data. Freeze the new idea for future observation.

## 007 - Returning to the midpoint

[Study 007](reports/007/results.md) independently tested 274 failed breaks of 25-bar ranges in both directions over 2019–26. At the centre the strategy earned +31.73R with 9.82R drawdown, versus +44.83R and 14.48R at the opposite edge. Waiting for the far edge lost money on longs. Keep this sample separate from study 006 and compare both exits on future data. [Interactive examples](reports/007/mean-reversion.html)

## 008 - Combining the setups without duplicate entries

[Study 008](reports/008/results.md) froze the comparison in 9201326. Across 1,969 Nifty spot sessions in 2019–26, 94 breakout and 274 reversion candidates overlapped on ten days. The first eligible signal rule with opposite ties skipped produced 355 entries, +88.11R, 49.01% wins and 11.08R drawdown. [Chart and execution sensitivity](reports/008/comparison.svg)

The previous dynamic rules plus failed-floor longs gave +114.68R, 50.00% wins and 11.49R drawdown. The extra 2.89R on 119 additional entries reverses under two points of assumed friction per trade. These years were already studied. Keep the previous strategy as the benchmark for future observation and evaluate execution using actual option prices separately.

## 009 - Why ceiling shorts contributed more and how to screen floors

[Study 009](reports/009/results.md) followed the plan frozen at 79b09cc. The 149 accepted ceiling shorts won 44.30% but their winners averaged +2.21R. Pre-noon entries earned +66.01R. A follow-up comparison limited all shorts to 30 minutes and found a smaller morning advantage. These are descriptive results.

Across 2019–26 the bullish return candle filter earned +124.69R, won 52.68% and drew down 13.64R. It lagged all floors by 3.04R in 2025–26. A flat/down pre-box move earned +124.56R with 11.28R drawdown. These alternatives need fresh data and separate observation against both baselines. [Pre-entry checks](reports/009/filter-guide.svg)
