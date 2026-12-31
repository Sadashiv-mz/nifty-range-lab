# 009 · Failed ceilings and failed floors on Nifty 50

**Morning entries and large winners explain most of the historical short return.** The 149 failed-ceiling shorts earned +69.15R. Of that, +66.01R came from 82 entries before noon IST. The strategy won fewer than half its shorts, but the average winner was more than twice the size of the average loss.

**Two simple long filters stood out.** Requiring a bullish return candle produced the highest combined total, but increased drawdown and lagged unfiltered longs in the last two years. A flat or downward move before the box produced nearly the same total with a smaller drawdown. Treat the latter as a candidate for future testing. It was the runner-up in training and stood out after comparing periods.

[Plan frozen in 79b09cc](plan.md) · [All comparisons](comparison.tsv) · [Floor trades alone](floor_only.tsv) · [Short and long exit analysis](attribution.tsv) · [Monthly results](months.tsv)

## Which rule changed the combined strategy?

All figures use the same 1,969 complete Nifty 50 spot sessions from 2019 through 30 December 2026. These are equal-risk gross results. The final column is a subset of the full result. Each strategy takes at most one trade per session.

| Failed-floor long policy | Trades | Wins | Total R | Win rate | Max drawdown | 2025–26 R |
|---|---:|---:|---:|---:|---:|---:|
| Skip all floors | 241 | 120 | +111.79 | 49.79% | 11.64R | +13.80 |
| Accept every eligible floor | 360 | 180 | +114.68 | 50.00% | 11.49R | +17.10 |
| Bullish return candle | 298 | 157 | **+124.69** | **52.68%** | 13.64R | +14.07 |
| Flat or downward move before box | 300 | 153 | +124.56 | 51.00% | **11.28R** | **+18.48** |

Bold marks the leading values among these four comparisons. The first two reproduce the previous study. In the third row, the 2019–24 selection gained 10.01R over all floors for the full period but gave up 3.04R in 2025–26. The fourth row gained 9.88R overall and 1.37R in 2025–26. The difference between the two filters was only 0.13R overall, while their maximum drawdowns differed by 2.36R.

### How to apply either long filter

![Illustration of the four completed bars before the range and the bullish reclaim candle](filter-guide.svg)

1. Draw the [original 25-bar range](../003/rules.md) on completed 15-minute candles. Freeze its ceiling, floor and 14-bar average true range (ATR). Do not shift the box after a breach.
2. **Filter A, pre-box direction.** At formation, record the four completed candles immediately before the first candle in the box. Compare the fourth close with the first open. Keep the long candidate if the close is lower or equal. A rise disqualifies it. These are not the four bars leading up to the trade.
3. For either version, require the first breach below the floor and a strict close back inside on the same candle or the next. Reject a breach across both edges or a second candle that breaches the opposite edge.
4. **Filter B, candle colour.** As a separate alternative to A, require the candle that actually closes back inside to close above its own open. Reject a red or flat candle. If recovery takes two candles, measure the second. A green candle still below support does not qualify.
5. Decide from completed candles. At the next open, keep only a fill strictly above the floor and below the midpoint. Stop half a frozen ATR below the failed move's lowest low. Target the midpoint. Reject risk under 0.25 ATR. No new entries from 15:00 IST. Flatten by the 15:20 open.
6. Keep the [study 008 expanded strategy](../008/results.md#how-the-highest-gross-version-differs) for the other signals. Confirmed 13-bar breakouts use 6R. Failed ceilings use 6R if the four bars before the 25-bar range moved down, otherwise 3R. A filtered-out floor leaves the day available. Take the first eligible signal only. A simultaneous failed ceiling takes priority. Otherwise skip opposing ties and prefer continuation on same-direction ties.

A and B were tested separately. Stacking them would create another strategy. This study does not estimate its results.

### Isolating the long trades

| Floor subset | Trades | Wins | Total R | Win rate | Max drawdown | 2025–26 R |
|---|---:|---:|---:|---:|---:|---:|
| All eligible | 124 | 62 | +5.35 | 50.00% | 6.62R | +3.31 |
| Bullish candle | 58 | 37 | +11.90 | 63.79% | 3.06R | +0.27 |
| Flat or bearish candle | 66 | 25 | −6.55 | 37.88% | 13.69R | +3.04 |
| Pre-box move flat or down | 62 | 34 | +11.90 | 54.84% | 3.11R | +4.68 |

The subsets overlap. Filtering the floor also restored four breakouts in the bullish version and two in the pre-box version. This is why the portfolio change differs from the sum of removed long returns. Only 13 bullish-candle longs and 17 pre-box-filtered longs occurred in 2025–26.

## Why were the ceiling shorts profitable?

### 1. A close back inside separated two different outcomes

In a separate diagnostic, take the first one-sided ceiling breach of each activated 25-bar box. Classify it at its first close, then simulate shorting at the next open with a 3R target and a stop half a frozen ATR above the high. Use minimum risk and trading-hour restrictions. The outside group includes any later recoveries, since those were unknown at this decision point.

| First breach close | Entries | Total R | Win rate | Max drawdown | 2019–24 R | 2025–26 R |
|---|---:|---:|---:|---:|---:|---:|
| Strictly inside | 128 | +48.12 | 43.75% | 10.48R | +39.89 | +8.23 |
| Still above ceiling | 121 | −22.22 | 21.49% | 27.56R | −15.93 | −6.29 |

The difference persisted in both periods. This supports waiting for rejection in this sample. It does not prove a liquidity sweep, trapped buyers or institutional selling. The groups can differ in volatility, time of day and stop size. These diagnostic trades are separate from the 149 accepted shorts and must not be added to them.

### 2. Payoff mattered more than win frequency

On the 149 accepted short trades, 66 winners averaged +2.21R and 83 losers averaged −0.92R. The 29 full target exits earned +99R. The 72 stops lost 72R and 48 timed exits netted +42.15R. That gives +69.15R, a 44.30% win rate and a 14.07R drawdown for shorts alone.

The ten largest winners contributed 46.98R. Removing them left +22.16R. The sample weakened from +62.48R in 2019–24 to +6.66R in 2025–26. Short returns were −4.71R in 2025 and +11.37R in 2026.

### 3. Morning shorts had larger wins

| Scheduled entry | Trades | Total R | Win rate | Mean winner | Max drawdown | 2025–26 R |
|---|---:|---:|---:|---:|---:|---:|
| Before noon IST | 82 | +66.01 | 46.34% | +2.84R | 5.97R | +7.31 |
| Noon onward | 67 | +3.13 | 41.79% | +1.36R | 15.74R | −0.65 |

Morning trades hit 24 full targets versus five later. As a follow-up after seeing this split, impose the same 30-minute maximum holding time on each short. Morning returns averaged +0.265R versus +0.056R later, compared with +0.805R versus +0.047R at the normal cutoff. Equal time substantially reduced the gap, but some difference remained. Even at a fixed 3R target the equal-time results were +0.273R versus +0.056R per entry.

These are subgroup results on already accepted shorts. A morning-only portfolio would require rerouting all signals. This test does not claim that dropping later shorts improves the combined strategy.

### 4. Different targets alone cannot explain the gap

Replay the 149 ceiling shorts and 124 floor longs accepted in study 008 with the same target multiples. Keep their original stops and 15:20 exit.

| Exit | Ceiling R | Ceiling win | Ceiling drawdown | Floor R | Floor win | Floor drawdown |
|---|---:|---:|---:|---:|---:|---:|
| Fixed 3R | +57.89 | 44.97% | 10.47R | −3.67 | 33.87% | 19.84R |
| Fixed 6R | +66.11 | 40.27% | 15.59R | −0.95 | 33.87% | 18.77R |
| Stop or timed exit only | +69.37 | 40.27% | 17.33R | −0.26 | 33.87% | 18.77R |
| Existing short targets / floor midpoint | +69.15 | 44.30% | 14.07R | +5.35 | 50.00% | 6.62R |

The variable target gained 3.03R versus a fixed 6R short and 11.26R versus a fixed 3R short. In 2025–26, however, the fixed 3R short earned +9.86R versus +6.66R for the variable exit. The pre-existing long and short screens differ. Requiring the correct half for midpoint exits on both sides still gave +28.10R on 145 shorts versus +5.35R on 124 longs.

## Reliability checks

The [selection plan](plan.md) compared ten yes/no questions in both directions, plus two baselines. To qualify, a filter had to keep and remove at least 20 floor longs in training. The bullish candle ranked first in 2019–24. It also won every annual training run using earlier years only. The flat/down pre-box filter ranked second in 2019–24. Its appeal after reviewing later results is exploratory.

| Same 2022–26 dates | Trades | Total R | Win rate | Max drawdown |
|---|---:|---:|---:|---:|
| No floors | 153 | +62.79 | 49.02% | 11.64R |
| All floors | 222 | +70.48 | 50.00% | 11.49R |
| Annual selection | 186 | +67.23 | 51.08% | 13.64R |
| Pre-box flat/down, retrospective | 190 | +72.81 | 50.53% | 11.28R |

- The observed advantage over all floors had a paired 95% resampling interval of −12.00R to +34.13R for the bullish candle and −5.73R to +27.48R for the pre-box filter. These use 10,000 draws of circular three-month blocks. Both include zero and omit selection uncertainty.
- Subtracting two index points per completed trade left +93.45R with all floors, +107.67R with the bullish filter and +106.74R with the pre-box filter. These are hypothetical execution stresses. They do not model the ₹60 options round trip.
- Removing the three best trades in 2025–26 left +3.57R with all floors, +0.53R with bullish candles and +4.94R with the pre-box filter. The whole sample was previously examined. Retain the unfiltered version as a benchmark and compare future signals before relying on either filter.

## Reproduction and records

Run `python rejection_study.py PATH_TO_SPOT_DIRECTORY` from the project root against the [study 003 input](../003/method.md), then `python -m unittest discover -s tests -q`. The run checks the input hash, reproduces both study 008 baselines and checks exits against direct price comparisons. Only spot candles enter these simulations. Gross R sums equal-risk outcomes. One R is the initial stop distance. Win rate counts positive exits and drawdown tracks the decline from the previous cumulative closed-trade peak, including starting zero. Stops fill at the open on adverse gaps. Otherwise assume stop first for ambiguous minutes. Rounding is independent.

- [Combined results by year](comparison.tsv) · [Floor-only results](floor_only.tsv) · [Monthly comparison](months.tsv) · [Trades by rule](trades.tsv). Filter on one rule before summing. The same trade appears in different simulations. `selected` repeats `bullish_yes` and `prior_rise_no` means flat/down.
- [Pre-entry observations](floor_signals.tsv) · [All training ranks](training.tsv) · [Annual decisions](annual_choices.tsv) · [Paired uncertainty](paired.tsv). Each flag uses only information through the signal close. Entry eligibility uses the opening price separately.
- [Attribution summary](attribution.tsv) · [Alternative exit replays](exit_replays.tsv) · [Equal-time check](time_check.tsv) · [Equal-time trades](time_trades.tsv). The 30-minute comparison was added after reviewing morning results.
- [Source](../../rejection_study.py) · [Tests](../../tests/test_rejection.py) · [Diagram](filter-guide.svg)
