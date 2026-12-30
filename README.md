# Nifty 50 range lab

Research on drawing 15-minute ranges and identifying failed breaks. Offline research only. No order placement.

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
