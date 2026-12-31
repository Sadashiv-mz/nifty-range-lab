# 006 · Can you choose 3R or 6R before entry?

**No single condition reliably beat a fixed 6R target.** On confirmed breaks, almost all the extra return from 6R came before noon. On failed breaks, the result depended on the direction of the move before the range. The second observation led to a new rule that still needs fresh data.

[Decision plan](plan.md) · [Trade-by-trade results](entries.tsv) · [All conditions](conditions.tsv) · [Mean reversion lesson](../007/results.md)

## Long target fixed at 2R

Every row uses the same 51 longs and 190 shorts. Total R, win rate and maximum drawdown cover January 2019 through 30 December 2026. The last column covers the final 72 trades only.

| Short exit | Total | Win rate | Max drawdown | 2025–26 |
|---|---:|---:|---:|---:|
| Always 3R | +85.43R | 50.21% | 11.47R | +13.03R |
| Always 6R | +96.92R | 47.30% | 12.20R | +6.87R |
| Confirmed breakdown 6R, failed upside break 3R | +88.70R | 50.21% | 11.47R | +13.30R |
| Downward move before box 6R, otherwise 3R | +97.44R | 49.79% | 11.64R | +10.10R |
| **Exploratory combination below** | **+99.95R** | **49.79%** | **11.64R** | **+10.10R** |

### A rule to test on future sessions

1. Draw the [original 13-bar and 25-bar boxes](../003/rules.md). Record the four completed 15-minute candles immediately **before the first bar of the frozen box**. Include previous-session bars as needed. Do this when the box is fixed.
2. For a confirmed 13-bar breakdown, wait for the close below the floor, retest and confirmation. Use 6R on the short. Keep confirmed longs at 2R in the main comparison.
3. For a failed break above the 25-bar ceiling, wait for a close back inside on the breach candle or the next. Compare the close of the fourth pre-box candle with the open of the first. If lower, use 6R. If equal or higher, use 3R. The four bars just before entry would measure a different move.
4. Decide the multiple before the next open. At entry, measure 1R from the fill to the initial stop. For a short entry of 25,080 with a stop of 25,110, risk is 30 points. The targets are 24,990 at 3R and 24,900 at 6R. Keep the original stop and close any remaining position at 15:20 IST.

The combination was constructed after inspecting the results. Compared with 6R shorts, it switched 81 targets, changed 25 actual outcomes and made six additional trades profitable. The advantage was **−0.20R in 2019–24 and +3.23R in 2025–26**, or +3.03R overall. The paired 95% bootstrap range was −21.95R to +29.73R. A single trade that reverses from +3R to −1R can swing this comparison by 4R. This is too little evidence to assume a lasting advantage.

## Which conditions mattered?

Each row compares 3R with 6R on the same subset. These rows overlap. The first three cover confirmed breakouts in either direction, temporarily varying long targets as well. The final three cover only failed upside breaks traded short. “Changed” counts entries whose realised return differed. A timed exit can be profitable without touching the target.

| Pre-entry observation | Trades | Changed | Total at 3R | Total at 6R | 6R minus 3R |
|---|---:|---:|---:|---:|---:|
| Confirmed break, any time | 92 | 13 | +34.67 | +42.64 | +7.97 |
| Confirmed, entry before noon IST | 27 | 7 | +16.74 | +24.69 | +7.95 |
| Confirmed, noon or later | 65 | 6 | +17.93 | +17.96 | +0.02 |
| Failed upside break, any prior move | 149 | 37 | +57.89 | +66.11 | +8.22 |
| Failed, pre-box move down | 68 | 12 | +9.97 | +21.23 | +11.26 |
| Failed, pre-box move flat or up | 81 | 25 | +47.92 | +44.89 | −3.03 |

The morning advantage for confirmed breaks was +5.99R in development and +1.96R later. Only three morning results changed in the later years. The afternoon difference was negligible. The apparent benefit of 6R after a downward move on failed breaks reversed from +14.45R to −3.20R. In 2025–26, **3R earned more on both failed-break groups**. The historical pattern may change again.

For confirmed breaks alone, both targets won 58.70% and had a maximum drawdown of 4.89R. For failed upside breaks, 3R won 44.97% with 10.47R drawdown. At 6R those figures were 40.27% and 15.59R. Wider targets increased full-period total R on this group at the cost of a deeper drawdown.

## Allowing both sides to use 3R or 6R

| Rule | Total | Win rate | Max drawdown | 2025–26 |
|---|---:|---:|---:|---:|
| Always 3R | +92.56R | 50.21% | 11.47R | +15.03R |
| Always 6R | +108.76R | 47.30% | 11.64R | +10.57R |
| Confirmed 6R, failed 3R | +100.53R | 50.21% | 11.47R | +16.99R |
| Exploratory combination with confirmed longs raised to 6R | +111.79R | 49.79% | 11.64R | +13.80R |

## How much survived chronological testing?

The [plan](plan.md) was committed before inspecting the condition splits. On 2019–24, fixed 6R beat all 22 single-condition alternatives for both comparisons by total R. Applying that choice unchanged in 2025–26 earned less than 3R. These years were seen in earlier research, so even the chronological check is exploratory.

Each January from 2022 through 2026 we also chose the highest prior cumulative R using only earlier years. In 2022 and 2023 it chose 6R when the move before the box agreed with the trade and 3R otherwise. From 2024 onward it chose fixed 6R. The exploratory combination was excluded from selection.

| 2022–26, same 153 entries | Total | Win rate | Max drawdown |
|---|---:|---:|---:|
| Long 2R, short 3R | +47.63R | 49.67% | 11.47R |
| Long 2R, short 6R | +61.49R | 47.71% | 12.20R |
| Long 2R, reselect shorts annually | +48.67R | 47.71% | 12.20R |
| Both 3R | +52.57R | 49.67% | 11.47R |
| Both 6R | +71.72R | 47.71% | 11.64R |
| Reselect both annually | +55.28R | 47.71% | 11.64R |

## Reproduction and files

Use the [study 003 input](../003/method.md) and run `python target_conditions.py PATH_TO_SPOT_DIRECTORY` from the repository root. This also regenerates study 007. The private input must match the recorded file hash. The run rebuilds the original 241 signals from 1,969 full Nifty 50 index sessions, checks the original returns against study 004, and evaluates the last completed 15-minute bar before entry. No volume, futures or options enter the model.

The first eligible trade per date wins, with failed breaks first on ties. Stops and targets use one-minute candles, gap stops fill at the open, and ambiguous intraminute touches use the stop first. One R is initial risk. Gross R sums equal-risk trades. Drawdown measures the largest fall from a prior cumulative R peak, starting at zero for each sample. Win rate counts positive exits. Figures are rounded independently. The ₹60 option round trip requires option prices to model net returns.

- [All target comparisons](comparison.tsv) include each year. Mode `short` holds longs at 2R. Mode `all` varies both sides. The suffix `yes6` gives 6R on true and 3R otherwise. `yes3` reverses this.
- [Training scores](training.tsv) apply to the selected direction(s) only. [Annual decisions](annual_choices.tsv) use the preceding years. [Monthly results](months.tsv) include inactive months and restart drawdown each month.
- [Condition splits](conditions.tsv) show both branches of all 11 questions for each group. See [definitions](plan.md). The four-bar return ends with the signal candle for `hour_aligned` and immediately before the box for `push_aligned`. The ATR comparison uses the last completed bar versus the frozen box ATR. A zero-size subgroup carries no evidence.
- [Entry ledger](entries.tsv) records side (+1 long, −1 short), minutes from 09:15 IST, flags, candidate returns, selected targets and observed results. Annual selections start in 2022. [Paired differences](paired.tsv) use 10,000 resamples of circular three-month blocks of monthly R differences. They exclude parameter selection uncertainty.
- [Source](../../target_conditions.py) · [Tests](../../tests/test_targets.py) · [Earlier target comparison](../005/results.md)

Keep the rule unchanged for future observation and compare it against both fixed targets before drawing a stronger conclusion.
