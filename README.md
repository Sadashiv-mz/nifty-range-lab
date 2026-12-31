# Nifty 50 range lab

Research on drawing 15-minute ranges and identifying failed breaks. Offline research only. No order placement.

## Latest study · Failed ceiling shorts and failed floor filters

[Study 009](reports/009/results.md) found that 82 pre-noon shorts accounted for +66.01R of the +69.15R from failed ceilings. Among long filters, a bullish return candle led in training but lagged unfiltered entries in 2025–26. [Filter diagram](reports/009/filter-guide.svg) · [All comparisons](reports/009/comparison.tsv) · [Monthly results](reports/009/months.tsv)

## Study 008 · Breakout or mean reversion?

[Study 008](reports/008/results.md) combines confirmed breaks with failed breaks under a one-trade-per-day limit. The main rule earned +88.11R on 355 entries. Keeping the earlier dynamic exits and adding failed floors earned +114.68R on 360 entries. Its 2.89R advantage over the earlier strategy disappeared with 0.88 index points of assumed friction per round trip. [Chart](reports/008/comparison.svg) · [Overlaps](reports/008/overlaps.tsv) · [Monthly results](reports/008/months.tsv)

## Studies 006 and 007 · Exit targets and range mean reversion

[Study 006](reports/006/results.md) compares 11 pre-entry conditions on the same 241 index entries. Fixed 6R led during training. A follow-up rule for failed breaks improved on fixed 6R shorts by 3.03R in hindsight and needs new data.

[Study 007](reports/007/results.md) explains how to trade a rejection back into a range. Over 274 separate simulations, the midpoint exit won more frequently and the opposite edge earned more total R. [Interactive lesson](reports/007/mean-reversion.html) (download and open locally)

## Study 005 · 2R longs and 6R shorts

[Study 005](reports/005/results.md) returned +96.92R across 241 Nifty 50 spot entries. Extending shorts from 3R to 6R added 11.49R overall but cost 6.16R in 2025–26. [Monthly results](reports/005/months.tsv)

## Study 004 · Different targets for longs and shorts

[Study 004](reports/004/results.md) holds longs at 2R. A 3R short target gave the highest development return relative to drawdown. Across 241 spot entries this produced +85.43R, including +13.03R in 2025–26. [Trade comparison](reports/004/trades.tsv)

## Study 003 · Nifty 50 spot only

[Full analysis](reports/003/results.md) · [Exact range rules](reports/003/rules.md) · [Calendar](reports/003/calendar.md) · [Charts](reports/003/charts.md) · [Portable HTML](reports/003/nifty-spot.html)

The 6R pair combined short failed breakouts with confirmed breakouts in both directions. It earned +108.76R across 241 simulated index entries. The 2025–2026 slice contributed +10.57R. Without its three largest winners the slice lost 7.43R. These figures do not measure an options account. See [reproduction steps](reports/003/method.md).

## Earlier studies

- [Video guide, five chart frames and test rules](docs/Nifty-range-guide.md)
- [Interactive example](docs/range-replay.html) (download and open in a browser)
- [Research log and decisions](RESEARCH.md)
- [001 · Original rules and sensitivity checks](reports/001/results.md)
- [002 · Three tests without a mandatory push](reports/002/results.md)

The initial rules are frozen in the first commit. The Nifty thresholds are hypotheses. The video does not disclose an exact algorithm.

## First finding

Across 1,476 complete sessions in 2019–2024, the original detector accepted just one range. The three low tests began at 11:30, 12:30 and 14:00 IST on 7 December 2023. The floor was 20,901 and the ceiling was 20,927. The box became knowable only at 14:30. The 14:45 bar closed below the floor and the 15:00 bar closed back inside. A simulated 15:15 entry left 15 minutes until the close.

![Nifty 50 on 7 December 2023 with the original fixed boundaries](reports/001/first-example.svg)

Removing the four-candle push filter at identical evaluation times produced 60 boxes and 10 eligible entries. This measures sensitivity to the definition of a push. Neither sample establishes profitability.

## Reproduce the reports

Use Python 3.12 and a private, start-stamped one-minute CSV at `data/nifty50_1m.csv`. Required columns are `datetime,open,high,low,close,contract`. Include the timezone offset in datetime and use `NSE:NIFTY50-INDEX` as the contract. Never commit the CSV.

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python study.py
python range_audit.py
```

Both scripts accept a different input path as their first argument. On the research machine, use `../nifty-nill-backtest/data/nifty50_1m.csv`. The scripts use no network access or broker credentials. The data audit includes 2025–2026, while strategy evaluation stops at the end of 2024.
