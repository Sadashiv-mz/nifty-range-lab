# 005 · Nifty 50 spot with 2R longs and 6R shorts

**The combination gained 96.92R over 241 simulated trades.** It finished positive in all eight calendar years through 30 December 2026. Moving the short target from 3R to 6R improved four years and hurt four, including both of the most recent years.

| Long / short | Win rate | Total R | Max drawdown | 2019–24 | 2025–26 | 2025–26 excluding three best trades |
|---|---:|---:|---:|---:|---:|---:|
| 2R / 3R | 50.21% | +85.43R | 11.47R | +72.39R | +13.03R | +4.03R |
| **2R / 6R** | **47.30%** | **+96.92R** | **12.20R** | **+90.05R** | **+6.87R** | **−9.40R** |
| 6R / 6R | 47.30% | +108.76R | 11.64R | +98.19R | +10.57R | −7.43R |

## Why the result changed

- **Extending shorts from 3R to 6R** improved 26 trades by a combined 47.77R and reduced 17 by 36.28R. The other 147 shorts were unchanged. Seven winners became losses. The net improvement was 17.65R in 2019–24, followed by a 6.16R disadvantage in 2025–26.
- **Capping longs at 2R instead of 6R** improved two trades, reduced eight and left 41 unchanged. Both targets produced 30 winning longs. The lower target gave up 11.84R.

## How often did trades win?

| Direction | Trades | Wins | Losses | Win rate | Full target reached | Total R | Longest win / loss streak |
|---|---:|---:|---:|---:|---:|---:|---:|
| Long, 2R | 51 | 30 | 21 | 58.82% | 10 | +14.10R | 5 / 5 |
| Short, 6R | 190 | 84 | 106 | 44.21% | 10 | +82.82R | 7 / 6 |
| Combined | 241 | 114 | 127 | 47.30% | 20 | +96.92R | 6 / 6 |

A win includes any positive timed exit. Only 10 of 190 shorts earned the full 6R. The average win was 2.07 times the average loss. Gross gains divided by gross losses in R gave a profit factor of 1.86. Average return was +0.40R per trade. Directional streaks count only trades on that side.

## Annual results

Across 1,969 complete sessions the strategy averaged 2.51 trades per month and 30.1 per year. Of [96 months](months.tsv), 45 gained, 42 lost and nine had no entries. The last column shows the difference from 2R longs with 3R shorts. Totals use unrounded trades.

| Year | Trades | Wins | Losses | Long R | Short R | Total R | Change vs 2R / 3R |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2019 | 26 | 10 | 16 | -1.00 | +8.72 | +7.72 | -2.78 |
| 2020 | 33 | 16 | 17 | +0.49 | +14.14 | +14.63 | +3.48 |
| 2021 | 29 | 15 | 14 | +2.99 | +10.08 | +13.07 | -3.08 |
| 2022 | 23 | 11 | 12 | +2.06 | +16.43 | +18.49 | +8.62 |
| 2023 | 30 | 16 | 14 | +8.35 | +17.08 | +25.43 | +7.81 |
| 2024 | 28 | 16 | 12 | +0.29 | +10.41 | +10.70 | +3.60 |
| 2025 | 39 | 14 | 25 | +4.83 | -3.86 | +0.98 | -3.98 |
| 2026 | 33 | 16 | 17 | -3.92 | +9.82 | +5.90 | -2.18 |

## How to reproduce the comparison

Keep the [study 003 range rules, entries and stops](../003/rules.md). One R is the initial entry-to-stop distance. Set the long target at entry plus 2R and the short target at entry minus 6R. Exit the entire position at the first stop or target, or at the 15:20 IST open. Use the open for gaps through stops and the stop first for ambiguous one-minute candles. Keep the stop fixed.

The replay used only Nifty 50 spot candles. To check it from the [study 004 trade file](../004/trades.tsv), use `revised_R` for longs and `original_R` for shorts, in date order. Both comparison columns use the same entries. The published file rounds each trade to five decimal places.

These are proposed exits for the research strategy. Both periods were already examined in [study 004](../004/results.md). Removing the three largest winners separately for each version measures sensitivity to a few trades. A fresh comparison needs future sessions. Gross index returns exclude execution costs. The ₹60 round trip applies to one options lot, which would require actual option prices to calculate net results.
