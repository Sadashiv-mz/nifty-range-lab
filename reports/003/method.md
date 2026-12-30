# Study 003 · Method and reproducibility

The input is a private, start-stamped FYERS Nifty 50 spot file. Both stages use only the NSE NIFTY50-INDEX contract. No volume or traded instrument enters the model. Retain exact 09:15–15:29 IST one-minute sequences. Nine observed dates lacked a full regular session. Entirely absent dates cannot be distinguished from holidays. The final available day was 30 December 2026. See [development dates](development-input.json) and [validation dates](validation-input.json). Late 2018 supplies warmup bars.

## Definitions decided for this research

These numerical rules are research choices. The original video does not give an exact algorithm. Unlike study 001, this study permits wider bands and prior sessions. Index levels model hypothetical fills only.

- Aggregate from 09:15 to 15-minute bars. Use the simple 14-bar average true range, including the gap from the previous included close. True range is the larger of the high and previous close minus the smaller of the low and previous close. Freeze this ATR at the end of the candidate window.
- Same-day boxes use 8 or 13 complete bars of that day. Rolling 13 or 25 bars include prior sessions as needed. Prior-only boxes use the previous included session's last 13 or 25 bars and evaluate only at the new open. An omitted day is skipped. The rolling and prior-only variants never hold a position across sessions.
- Wick lines use sample extremes. Body lines use the highest and lowest open or close. For the cluster method evaluate all observed lows as floor centres, count neighbors within 12% of the total high-low span, prefer the outermost centre on ties and use its neighborhood median. Mirror for highs. At least 80% of closes must be inside inclusive, with the last strictly inside. Width must be 1.25–6 frozen ATR.
- A wick high or low must lie within 10% or 20% of width in either direction from its edge. Count the visit only after a later close retreats 35% of width or more. Require at least three separate completed visits on one edge and at least one on the other. The trade edge itself may have fewer than three visits.
- The preceding push is the signed four-bar move from first open to last close, divided by the ATR before those four bars. Require at least 0, 1.5 or 2.5 in absolute value. Zero disables the push magnitude requirement. Test either direction, long only, short only, with the push and against it.
- Freeze the first valid window per method per day, at 09:15 or a quarter hour up to 14:30 inclusive. The activation open must be inside. A failed activation or a disallowed trade consumes the candidate. No direction or later breach can redraw the window.

## Simulated execution

- Range trades use the first minute trading through an edge at the edge price. At 09:15 wait one complete minute first. A limit trade assumes no price improvement on gaps. A minute crossing both edges is ambiguous and excluded. Allow an entry-minute stop but never an entry-minute target on a limit order. Target the opposite edge. The stop buffer is 0.5, 1 or 1.5 ATR outside the edge.
- For failed breaks use the first strict wick breach, then a close back inside on that candle or the very next candle. Reject a return that traverses the opposite edge. A close exactly on the breached boundary is inconclusive. Use the entire excursion extreme plus the stop buffer.
- For confirmed breaks, ignore wick-only probes, then use the first close outside. Require a retest of the line within 0.1 ATR or through it during the next three bars, with no intervening close back inside. The immediately following close must extend beyond the breakout close. Stop beyond the more adverse of the boundary or retest extreme plus the buffer. No second attempt.
- For both directional styles test 5- or 15-minute triggers. No entry on a breach bar that crossed both sides. Enter the next open before 15:00. Reject risk below 0.25 ATR. Test 1.5, 2, 3, 4 and 6 times risk. See the [selected rules](rules.md).
- Replay stops and targets on one-minute data. A gap beyond the stop uses the open, a favorable gap uses the target, and an ambiguous intraminute tie goes to the stop. Exit remaining trades at the 15:20 open. Index points ignore tick rounding and tradeability. A perfect next-open fill is an assumption. See the delay test in [diagnostics](diagnostics.md).
- Entry price minus stop in absolute points defines 1R. Sum signed point moves divided by each trade's risk, without compounding. Drawdown is the decline from the running peak of cumulative closed R, including the initial zero. Losses and wins use strict signs. Flat outcomes interrupt both streaks.

## Run locally

Python 3.12 with the pinned requirements. The first command rebuilds the development grid and frozen choices. For a validation-only replay with the committed rules, skip that command. Keep raw data local. No network calls.

~~~powershell
$inputDir = '../nifty-nill-backtest/data'
python lab.py $inputDir
python validate.py $inputDir
python walk.py $inputDir
python exits.py $inputDir
python review_charts.py $inputDir
python publish_study.py
python -m unittest discover -s tests -v
~~~

The scripts assume an input named nifty50_1m.csv. Research tables are derived summaries. The development grid lists configurations with at least one trade. Counts of grid rows should never be interpreted as the number of independent experiments.
