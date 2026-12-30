# Drawing a Nifty 50 range

**Study guide and proposed test rules · Version 1 · No Nifty results yet**

The source is the supplied 15:57 CapitalCharts video about Patrick Nill. At 01:00 the presenter describes summarising interviews. At 10:25–10:32 he says the exact drawing rules are private. The first section records the evidence. The numbered test in the second section is my own translation into repeatable rules.

## 1 · Read the chart the way the presenter does

**03:56–04:50 · Find the move, then the pause.** Start on the four-hour chart to locate older sideways areas and the direction price came from. Switch to 15 minutes for the decision. Three or five minutes are optional for execution. A sharp rise then sideways trading near the top makes a P. A sharp fall then sideways trading near the bottom makes a lower-case b. The vertical move stays outside the rectangle. The letter describes the preceding move and does not dictate the trade direction.

**04:51–05:41 · Look for three distinct visits to one edge.** Start the box where price begins going back and forth. Draw the floor through the area where separate declines repeatedly stop. Draw the ceiling where rallies stall. Extend both horizontally. Price must move away before the next visit counts. Adjacent candles resting on the line belong to one visit. The presenter describes half a day to a day as typical for a good P.

![At 05:08 the dashed floor runs through three tests. The spike at left remains above the ceiling.](05-08.png)

**What to notice at 05:08.** Cover the candles to the right of the second circle. There is a possible floor, but only two visits. Uncover the third. The first low extends below the dashed line and the top of the initial rally sits above the box. This suggests drawing through repeated turning areas. A strict candle-body rule or a rule using every extreme wick cannot be established from the video.

**05:43–06:19 · Optional context.** The presenter checks weekly volume profile. The upper and lower edges of the area containing roughly 70% of traded volume are VAH and VAL. He likes a box near one of them. They do not determine the two sides of the box. He does not specify the profile settings or whether to use a completed or developing week. For a price-only Nifty index file, omit this filter. Never use the completed profile of a week that has not yet ended at signal time.

### Example A · The floor fails briefly

![At 11:26 the Nasdaq chart shows three numbered visits to the floor.](11-26.png)

**11:20–11:39.** The first clear trough after the surge is the reference area. The later lows help locate the floor. The upper line sits near the highest rebound within the pause, below the original spike. After the three numbered visits, a new candle trades below the floor and closes inside that very candle. Keep the old floor in place to see the failure.

![At 11:39 the wick is below the floor and the close is inside.](11-39.png)

**11:43–12:15.** The example uses a Nasdaq buy limit at 29,500, a stop at 29,450 and an older price area at 29,750. The planned risk is 50 points and the reward is 250 points, or 5R before costs. Here 1R means the initial entry-to-stop risk. The presenter holds through the top of the current box.

### Example B · The ceiling fails one candle later

![At 12:52 the three numbered visits are along the ceiling, also after an upward move.](12-52.png)

**12:41–13:05.** Another P, this time with three marked visits at the top. The example labels the third approach before a clear reversal is visible. That leaves some discretion in what qualifies as a touch. An upside candle closes outside and the following candle closes inside. The presenter considers a short.

![At 13:04 a green candle closes above the box and the red candle returns inside.](13-04.png)

**13:08–13:46.** The Nasdaq sell limit is 31,060 with a stop at 31,100. One part exits at 30,991 and the stop moves to entry. The last part reaches 30,780. The 280-point or 7R figure applies only to that last part. At 13:46 the presenter explicitly says he chose two winners. These trades do not estimate a Nifty win rate.

### The three trades in the video

| Time | Setup | What the presenter looks for |
|---|---|---|
| 06:25–06:56 | Trade inside a wide box | Buy the floor or sell the ceiling with a limit order. Exit the entire trade at the other side. Avoid trades that cannot be monitored. |
| 06:57–07:44 | Confirm a breakout | Prefer a tight box after a strong move. Wait for a close outside, a retest of the edge and a further close in the breakout direction. The downside explanation calls for breaking the new low. |
| 07:45–08:38 | Trade a failed breakout | Look for a move outside and a close back inside. Trade toward the interior, with the stop beyond the failed move. A larger target can lie beyond the opposite side. |

**Risk and exits · 01:58–03:50, 08:39–10:13, 14:26–14:36.** Choose a visible invalidation level first and size the position second. Never widen a stop. The presenter wants at least 3R of potential reward. He can trail behind newly formed ranges, take partial exits on directional trades or project the original move at a new high. That projection repeats the length of the price move, not the size of the risk. He describes stopping after three or four losses in a day.

## 2 · My proposed Nifty 50 test

**Purpose.** Make two people draw the same box from the same completed candles. These numbers are hypotheses chosen before seeing the eight-year file. This strict intraday version will miss some longer, overnight and less tidy examples in the video.

1. **Use 15-minute Nifty 50 spot candles.** Use normal 09:15–15:30 IST cash sessions, aligned at 09:15, with 25 complete candles. Exclude incomplete sessions and flag special sessions separately. See [NSE market timings](https://www.nseindia.com/static/market-data/market-timings). Do not mix futures prices with spot prices in the box.
2. **Check a possible box at each close.** Once 17 bars are available in the session, take the most recent 13 as the pause and the four immediately before them as the push. Thirteen bars are 195 minutes, roughly half a cash session. The first possible confirmation is 13:30 IST. This rule cannot produce a morning trade from a same-day box.
3. **Draw the two lines.** Sort the 13 lows from smallest to largest. Use the second item as the floor. Sort the 13 highs from largest to smallest. Use the second item as the ceiling. Keep duplicate values. This ignores a single extreme on either side. Width is ceiling minus floor. Reject zero or negative width and any window with a close outside the lines.
4. **Verify the push.** Measure from the first push candle's open to the fourth push candle's close. Require a net move of at least twice the box width in either direction. For a rise, that last push close must be at or above the midpoint. For a fall, it must be at or below it.
5. **Count independent visits.** Set tolerance to 10% of width on either side of each line. A floor visit starts when a low is within tolerance of the floor. Count it once a later candle closes at or above the midpoint. Only then can a subsequent candle begin another floor visit. Mirror this for highs at the ceiling and a later close at or below the midpoint. Count the two sides separately. Skip a box if one candle spans both touch bands, since the order of events is unknown.
6. **Confirm and freeze.** Require three completed visits on the same side. The other side is set by step 3. Record the first qualifying box, timestamp and tested side. Do not retroactively trade the third visit. Do not slide or widen a confirmed box. If no window qualifies, skip the setup. Reset at session end.

### First trading test · Failed break only

Use only a breach of a side that qualified with three visits. After confirmation wait for the first breach of either edge. Ignore the box if the first breach is of an unqualified side or of both sides. Require the breach candle to open inside the box. Record these patterns separately.

- **Same candle** — Price goes strictly outside and that candle closes strictly inside.
- **Next candle** — Price closes outside and the very next candle closes strictly inside. Reject a move through the opposite edge in the meantime. Otherwise retire the box if the return fails. A close exactly on the line is inconclusive, so skip it.

For a first repeatable simulation, enter at the next 15-minute open only if still inside. For a long, place the stop one index point below the lowest price of the breach and return. For a short, put it one point above the highest price. Use a fixed 3R target for this baseline. Exit any remaining trade at the final session close. Skip an entry if there is no next bar that day. Use one attempt per box and one box per day. If both stop and target occur within one bar, assume the stop first unless finer data resolves the order. Account for gaps through stops at the first available price.

The next-open entry, one-point buffer, single exit and expiry rules are research choices. The video often uses limit orders and earlier price areas as targets. Compare those separately with a fill rule that never assumes an order existed before its signal. A favourable result in index points is not a tradable return. Price the actual instrument, account for slippage and fees, and check whether the minimum lot fits the risk budget.

### Worked example · Fictional prices

Four candles rise from 24,845 to 25,088. The next 13 candles have three lowest lows of 24,996, 25,000 and 25,004 and two highest highs of 25,104 and 25,100. The floor is 25,000, the ceiling is 25,100, the midpoint is 25,050 and the tolerance is 10 points. The 243-point push clears the 200-point requirement. Each low is followed by a close back above the midpoint. The box is now fixed.

A later low of 24,978 and close of 25,018 create a possible long. If the next open is 25,020, the simulated stop is 24,977. Risk is 43 points. A 3R target is 25,149. Moving the floor down to 24,978 would erase the very event being tested.

### When the data arrives

Use timestamp, open, high, low and close at 15-minute resolution or finer. Check timezone and whether timestamps denote candle opens or closes. Inspect missing bars, duplicates and special sessions. For a volume study use suitable traded-instrument data with price-level volume. Keep the final two years untouched during development. Report the counts of candidate boxes, confirmed boxes, trades and exits before interpreting win rate, average R, drawdown and performance after costs. If the strict same-day rule produces very few trades, report that result before testing longer windows separately.
