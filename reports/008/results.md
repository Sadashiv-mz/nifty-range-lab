# 008 · Breakout or mean reversion?

**The main combined rule returned +88.11R over 355 trades, with 49.01% wins and an 11.08R maximum drawdown.** It earned more total R than either component alone. Breakout alone had the highest win rate and smallest drawdown. The previous strategy already included failed upside breaks, so the more demanding comparison is whether adding failed floors improved it.

Keeping the previous exits and adding failed floors gave the highest gross result of the 12 variants, **+114.68R**. That was just 2.89R more than the previous +111.79R, with 119 extra trades and a longer losing streak. The gain disappears at an assumed 0.88 index points of friction per round trip. The historical evidence is too weak to justify those additional trades on return alone.

[Rules fixed before the run](plan.md) · [All variants and years](comparison.tsv) · [Every month](months.tsv) · [Trade ledger](trades.tsv) · [Conflicting signals](overlaps.tsv)

![Monthly cumulative R for the three strategies and the sensitivity of the difference to friction](comparison.svg)

## What to decide before entry

Watch two independent boxes on completed 15-minute Nifty 50 spot candles. Start checking at 09:15 IST and stop forming boxes after 14:30. The **13-bar box** tests continuation. The **25-bar box** tests rejection. They can have different boundaries.

Use [the study 003 drawing rules](../003/rules.md) for both. Include prior-session candles if needed. Freeze each length's first qualifying box, with the lowest and highest wick as edges. Width must be 1.25–6 times the 14-bar average true range (ATR) frozen at formation. Count three completed visits on one side and at least one on the other. A visit requires a wick within 20% of the width followed by a later close at least 35% of the width away from that edge. Require the final close and activation open strictly inside. Cancel a box if it opens outside or on a boundary.

### A. Continuation

1. Wait for a 15-minute close outside the 13-bar box. An initial breach across both edges cancels the setup.
2. Within three bars, require a retest within 0.1 frozen ATR of the broken edge or through it. The retest must close on the edge or outside. A close back inside cancels continuation.
3. The very next bar must close beyond the first breakout close in the breakout direction. This is the decision point. Plan the next open in that direction, targeting 6R.
4. For a long, put the stop half a frozen ATR below the lower of the ceiling and retest low. For a short, put it half an ATR above the higher of the floor and retest high.

### B. Reversion

Use the first breach of the 25-bar box. Reject a bar that breaches both sides. A close strictly back inside on the breach candle qualifies. If it closes beyond the breached side, allow only the following candle to close strictly inside without breaching the other edge. A close on the edge does not qualify.

| Evidence at the close | Next open required in main rule | Initial stop | Main target |
|---|---|---|---|
| Failed floor, close back inside | Between floor and midpoint | Half a frozen ATR below the failed move's lowest low | Midpoint |
| Failed ceiling, close back inside | Between midpoint and ceiling | Half a frozen ATR above the failed move's highest high | Floor |

The midpoint is halfway between the frozen floor and ceiling. Use both candles' extremes for a two-bar failure. [Worked examples](../007/results.md) and [interactive lesson](../007/mean-reversion.html).

**Timing matters.** Decide the setup and target type from completed bars. The next open is a final eligibility check and determines the point value of 1R. That price is unknown at signal close. The model assumes an immediate fill at that open. Reject risk below 0.25 frozen ATR or an entry at or after 15:00 IST. Use the first eligible opportunity. A rejected candidate does not consume the day's slot. After one entry, ignore every subsequent signal, even if the position closes early. Exit fully at the stop, target or 15:20 IST open, whichever comes first.

### C. Remove duplicate trades

If the main rule has two valid orders at the same instant, prefer continuation when directions agree and skip both when they conflict. Do not wait to see whether a better signal develops later. A failed 13-bar continuation alone cannot trigger a reversion trade. The 25-bar rule has to qualify independently.

- 94 standalone breakouts and 274 standalone reversions produced 368 eligible orders across 358 dates. Ten dates had two eligible orders.
- On seven dates the later order was ignored. On three dates simultaneous opposite orders were both skipped. No same-direction ties occurred. This leaves **368 − 7 − 6 = 355 trades on 355 distinct dates**, including 87 breakouts and 268 reversions.
- On 17 September 2019 the failed floor at 09:30 lost 1R. A later breakdown at 10:30 would have earned 4.33R. Only the loss counted. On 29 April 2022 a long breakout and a short rejection both triggered at 13:30. The main rule took neither.

The independent breakout count is 94 because two breakouts were suppressed in the old 241-trade strategy. Rebuilding the underlying candidates avoids inheriting those exclusions.

## Comparison on 1,969 complete sessions

All returns are gross simulated index R through 30 December 2026. The last column is part of the eight-year result. The two later years were already examined in other studies.

| Strategy | Trades | Total R | Win rate | Max drawdown | 2025–26 R |
|---|---:|---:|---:|---:|---:|
| Breakout alone, 6R | 94 | +43.24 | 58.51% | 4.89 | +7.14 |
| Reversion alone, both to midpoint | 274 | +31.73 | 50.73% | 9.82 | +6.35 |
| Reversion alone, both to far edge | 274 | +44.83 | 38.69% | 14.48 | +5.22 |
| Reversion alone, long to midpoint and short to floor | 274 | +51.83 | 45.26% | 11.66 | +6.67 |
| **Main combined rule** | **355** | **+88.11** | **49.01%** | **11.08** | **+16.03** |
| Combined, both reversions to midpoint | 355 | +70.82 | 53.24% | 10.65 | +15.71 |
| Combined, both reversions to far edge | 355 | +79.57 | 43.94% | 13.42 | +14.58 |
| Main with long breakouts at 2R | 355 | +76.27 | 49.01% | 11.08 | +12.33 |
| Main with at least 1R of room for reversion | 307 | +90.13 | 47.23% | 12.09 | +14.80 |
| Study 003, 6R on both setups | 241 | +108.76 | 47.30% | 11.64 | +10.57 |
| Study 006, previous dynamic exits | 241 | +111.79 | 49.79% | 11.64 | +13.80 |
| **Study 006 plus failed floors** | **360** | **+114.68** | **50.00%** | **11.49** | **+17.10** |

The extra 1R filter checked both the signal close and entry open for the correct half and sufficient reward relative to stop distance. It added 2.03R overall but increased drawdown and reduced later returns. The 2R long variant changed only confirmed long breakout targets. It lost 11.84R of total return without improving win rate.

## How the highest gross version differs

Keep all [study 006 dynamic exits](../006/results.md) and add the failed-floor long from the main rule. For failed ceilings, keep the earlier short rules. Before the 25-bar range starts, compare the open of the preceding four-bar sequence to its final close. A lower close means 6R, otherwise 3R. This version has **no upper-half entry filter on failed ceilings**. If the earlier failed-ceiling setup ties with continuation, it has priority, including on 29 April 2022. All other ties follow the main rule.

| Accepted signal | Trades | Wins | Total R |
|---|---:|---:|---:|
| Confirmed upside breakout | 51 | 30 | +25.94 |
| Confirmed downside breakout | 36 | 22 | +14.24 |
| Failed ceiling, 3R or 6R | 149 | 66 | +69.15 |
| Failed floor, midpoint | 124 | 62 | +5.35 |
| **Total** | **360** | **180** | **+114.68** |

Seven later orders, two opposing pairs and one lower-priority simultaneous order were excluded from 372 eligible signals. The 124 failed-floor longs contributed 5.35R, but five previous breakouts were displaced or skipped. The net increase was 119 trades and 2.89R. This version averaged 3.75 trades per month, with 59 positive months, 35 negative months, one flat active month and one inactive month. The longest streaks were eight wins and nine losses. The previous version had six of each.

## Annual record

| Year | Main trades | Main R | Previous R | Previous + floors trades | Wins | Previous + floors R | Drawdown within year |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 43 | +4.12 | +12.25 | 44 | 19 | +6.59 | 8.00 |
| 2020 | 41 | +7.67 | +18.35 | 41 | 21 | +18.92 | 3.46 |
| 2021 | 53 | +13.56 | +18.40 | 53 | 29 | +18.69 | 4.51 |
| 2022 | 28 | +12.95 | +15.54 | 30 | 15 | +17.85 | 4.00 |
| 2023 | 46 | +24.29 | +24.59 | 47 | 23 | +22.99 | 6.97 |
| 2024 | 45 | +9.48 | +8.86 | 45 | 27 | +12.54 | 5.00 |
| 2025 | 55 | +10.07 | +6.19 | 55 | 22 | +6.12 | 11.49 |
| 2026 | 44 | +5.96 | +7.61 | 45 | 24 | +10.99 | 6.66 |

## How reliable was the increase?

- Adding failed floors changed 2019–24 by −0.42R and 2025–26 by +3.31R. The 95% resampling interval for the eight-year difference was −21.65R to +27.62R. It includes both a loss and a gain. These are 10,000 circular three-month block resamples of paired monthly differences, without adjustment for strategy selection.
- Removing the three best trades separately in 2025–26 left +3.57R for the expanded version, +0.26R for the previous version and −2.49R for the main combination. This is a sensitivity check.
- Average gross R per trade fell from 0.464 to 0.319 after adding floors. Subtracting two index points per completed trade from each strategy gave +97.15R previously and +93.45R after adding floors. The difference reaches zero near 0.88 points. This is the crossing point between the two strategies, not the cost that makes either strategy unprofitable.
- Each trade contributes its own result divided by the initial entry-to-stop distance. Equal R weighting assumes constant risk per trade. An options lot is a different exposure. The ₹60 option round trip requires premium data and was not converted into index points. This test cannot establish net rupee profitability.

## Audit and reproduction

Use the [study 003 private spot input](../003/method.md). From the repository root run `python combine_setups.py PATH_TO_SPOT_DIRECTORY`, then `python reports/008/chart.py` and `python -m unittest discover -s tests -q`. [Source](../../combine_setups.py) · [Routing tests](../../tests/test_combine.py) · [Chart source](chart.py)

The run checks the input hash, all 1,969 sessions and exact entry dates, times, sides and returns against four earlier ledgers. The rules are research choices inspired by the range lesson. No futures, options or volume data enter the calculation. One-minute candles determine exits. Stop gaps fill at the open and ambiguous intraminute touches use the stop first. Drawdown is the largest drop in cumulative closed-trade R from a prior peak, starting at zero within each sample. Positive timed exits count as wins. Values are rounded independently.

- [Decisions](decisions.tsv) include rejected candidates and hypothetical returns of unused valid orders for auditing. Routing completes before any returns are computed. [Trades](trades.tsv) includes taken orders only. Filter to a **single strategy** before aggregating. Each strategy has unique trade dates. The same entry can appear in different comparisons.
- [Comparison](comparison.tsv) and [monthly records](months.tsv) use the strategy names in table order from the source. The main rule is `primary`, the previous version is `prior_dynamic`, and the expanded version is `add_floor`. Side +1 means long and −1 means short. Minutes count from 09:15 IST. The reversion count includes failed-ceiling trades with fixed R targets in the prior variants.
- [Paired differences](paired.tsv) and [primary overlaps](overlaps.tsv) explain the uncertainty and daily limit. Keep future comparisons on unseen dates separate from this historical sample.
