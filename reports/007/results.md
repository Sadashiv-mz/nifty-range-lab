# 007 · Trading a failed break back toward the range midpoint

A failed break gives a reason to study a return into the box. A confirmed break with a successful retest gives a reason to study continuation. For background on support, resistance and the risk of price leaving the range, see [Fidelity’s range trading guide](https://www.fidelity.com/learning-center/trading-investing/trading/range-trading).

Here the midpoint is a simple reference price halfway between the frozen boundaries. It is neither a volume-weighted price nor the average of all candles. The [video example](../../docs/Nifty-range-guide.md) shows a failed floor and a target beyond the box. The midpoint exit, thresholds and both-direction test below are our research choices.

[Interactive examples](mean-reversion.html) · [Plan](plan.md) · [All 274 entries](entries.tsv) · [Yearly results](comparison.tsv)

## 1. Draw and freeze the range

Use Nifty 50 spot on a 15-minute chart. At each quarter hour from 09:15 through 14:30 IST, look back at the last 25 **completed** bars, crossing to the previous session when necessary. Mark the lowest wick as the floor and highest as the ceiling. Calculate the midpoint as (floor + ceiling) ÷ 2.

Use the first qualifying box of the day. Its width must be 1.25 to 6 times the 14-bar average true range (ATR) at that point. ATR is the simple average of the last 14 true ranges, including overnight gaps. A true range runs from the lower of the bar low and previous close to the higher of the bar high and previous close.

Count a visit when a wick comes within 20% of the width of an edge and a later candle closes at least 35% of the width away from that edge. Count the next visit only after that return. Require three visits to one edge and at least one to the other. The last close must be strictly inside. Freeze the box and ATR. If the activation open is outside or on an edge, abandon it for the day.

## 2. Wait for a rejection

| Decision | Long from the floor | Short from the ceiling |
|---|---|---|
| First breach | A low below the floor | A high above the ceiling |
| Confirmation | A 15-minute close strictly back inside | A 15-minute close strictly back inside |
| Entry | Next open between floor and midpoint | Next open between midpoint and ceiling |
| Stop | Lowest low of the failed move minus half the frozen ATR | Highest high of the failed move plus half the frozen ATR |
| Midpoint exit | Centre of the box | Centre of the box |
| Alternative exit | Ceiling | Floor |

Use only the first breach. A wick beyond the edge with a close inside qualifies immediately at the close. If the candle closes beyond that same edge, allow just the next 15-minute candle to close strictly inside without crossing the opposite edge. Include both candles when measuring the extreme of a two-bar failure. A close right on the boundary fails the strict test.

**Skip the trade** if the first breach crosses both edges, confirmation is late, the entry is outside the designated half, risk is below 0.25 frozen ATR, or the next open is at or after 15:00. Take at most one entry per session. Keep the initial stop. Close any open position at 15:20 IST. A continuing move away from the range can hit the stop. A gap through the stop can cost more than 1R.

## 3. Work the numbers on the earlier diagram

These are illustrative prices. The two examples mirror each other. The full 25-bar qualifying window is assumed and the examples do not represent historical fills.

| Measurement | Failed floor | Failed ceiling |
|---|---:|---:|
| Floor / midpoint / ceiling | 25,000 / 25,050 / 25,100 | 25,000 / 25,050 / 25,100 |
| Extreme outside box | 24,978 | 25,122 |
| Close back inside | 25,018 | 25,082 |
| Assumed next open | 25,018 | 25,082 |
| Frozen ATR | 40 | 40 |
| Stop | 24,958 | 25,142 |
| Risk | 60 points | 60 points |
| Room to midpoint | 32 points or 0.53R | 32 points or 0.53R |
| Room to opposite edge | 82 points or 1.37R | 82 points or 1.37R |

The key calculation is room remaining divided by entry-to-stop distance. A 25,018 entry risks 60 points to seek 32 at the centre. If every trade ended at one of those two prices, the break-even win rate before costs would be 60 ÷ 92, or 65.2%. The historical sample below had different distances and timed exits. That example rate does not apply to the whole sample.

If the price instead closes below 25,000 twice, the floor has not been reclaimed in time. If the next open is 25,055 after a failed floor, the midpoint has already been passed. Both are skips. Never redraw the floor to include the new low after the breach.

## 4. What happened over eight years?

From 283 candidate failed breaks in either direction, 274 met the next-open location rule. Each target used the same entries. These trades are a separate study and may overlap with [study 006](../006/results.md). Do not add their returns together.

| Full exit | Trades | Target hits | Winners | Win rate | Total R | Max drawdown | 2025–26 R |
|---|---:|---:|---:|---:|---:|---:|---:|
| Midpoint | 274 | 112 | 139 | 50.73% | +31.73 | 9.82 | +6.35 |
| Opposite edge | 274 | 46 | 106 | 38.69% | +44.83 | 14.48 | +5.22 |

The midpoint won more often and had a smaller drawdown. Only 112 of the 274 trades actually reached the midpoint before their stop or cutoff. The other 27 positive results came from timed exits. The opposite edge earned more over eight years, with nine consecutive losses at worst versus six at the midpoint.

| Direction | Trades | Midpoint total | Opposite edge total |
|---|---:|---:|---:|
| Long from failed floor | 127 | +4.85R | −2.16R |
| Short from failed ceiling | 147 | +26.88R | +46.99R |

The short side accounted for the entire increase from waiting for the opposite edge. The long side lost money at that target. Both directions and targets were measured separately without fitting a new filter.

The study used 1,969 complete sessions through 30 December 2026. Returns are gross spot index R. There is no options execution, tax or fee model. See the [reproduction notes](../006/results.md#reproduction-and-files) and [source](../../target_conditions.py).
