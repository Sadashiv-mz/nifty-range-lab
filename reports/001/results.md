# 001 · How often does the original box appear?

Nifty 50 spot · 2019–2024 · 15-minute decisions · one-minute exit replay

**Complete sessions — 1,476 · Confirmed boxes — 1 · Eligible failed-break entries — 1**

The first qualifying box ends the search for that date, even at the closing bell. A box is a pattern, not necessarily a trade. The first breach consumes the box.

## What limits the sample?

| Sequential filter | Windows left |
|---|---:|
| Scanned before stopping | 13,280 |
| Positive width and all closes inside | 10,273 |
| Four-bar push and midpoint condition | 32 |
| No candle spans both bands | 31 |
| Three separate visits on one side | 1 |

Overlapping windows are dependent. The following counts use dates, one box at most per day.

| Year | Complete sessions | Boxes | Entries |
|---|---:|---:|---:|
| 2019 | 244 | 0 | 0 |
| 2020 | 249 | 0 | 0 |
| 2021 | 246 | 0 | 0 |
| 2022 | 246 | 0 | 0 |
| 2023 | 245 | 1 | 1 |
| 2024 | 246 | 0 | 0 |

### First breach outcomes

- No breach — 0
- Ambiguous or gap — 0
- Opposite edge — 0
- No return — 0
- No entry — 0
- Same candle — 0
- Next candle — 1

The last two categories are entries. An opening price on a boundary is treated as outside for signal and entry eligibility. A later close must reach the midpoint to complete each visit, including the third.

## Baseline diagnostics

| Day | Side | Return | Exit | Gross spot points | R |
|---|---|---|---|---:|---:|
| 2023-12-07 | Long | next candle | session close | 13.40 | 0.54 |

Entry at next bar open. One point beyond the breach extreme for the stop. A target gap fills at the target, a stop gap at the open. Stop first on ambiguous minutes. 3R target or final session close. These simulated index moves exclude costs and do not establish an executable return.

## Chart review

First eligible entry in chronological order, or first confirmed box if there are no entries.

![Example with frozen boundaries and separate tests](first-example.svg)

## One change at a time

These are exploratory counts. All other baseline rules stay fixed. A larger sample does not imply better trades.

| Variation | Windows scanned | Boxes | Same candle | Next candle | Entries |
|---|---:|---:|---:|---:|---:|
| Original | 13280 | 1 | 0 | 1 | 1 |
| 8-bar pause | 20664 | 0 | 0 | 0 | 0 |
| 10-bar pause | 17700 | 2 | 1 | 0 | 1 |
| 16-bar pause | 8853 | 1 | 0 | 0 | 0 |
| 1× push | 13266 | 5 | 1 | 1 | 2 |
| 1.5× push | 13270 | 3 | 0 | 1 | 1 |
| 15% tolerance | 13284 | 0 | 0 | 0 | 0 |
| 20% tolerance | 13273 | 2 | 0 | 0 | 0 |
| Two visits | 13203 | 12 | 0 | 2 | 2 |
| Outer wicks | 13284 | 0 | 0 | 0 | 0 |

Wider tolerance can exclude additional candles under the rule against touching both bands. It can also merge visits. The tolerance comparison cannot isolate the effect of proximity alone.

## Input audit

Existing local FYERS archive, NSE NIFTY50-INDEX, start-stamped minutes. No broker requests. Only sessions with exactly 375 minutes from 09:15 to 15:29 IST are retained. Entirely absent days are indistinguishable from holidays without an exchange calendar. Volume is unused. No retrospective filling.

- Complete 2019–2024 sessions — 1,476
- Complete 2025–2026 sessions — 493 (quality check only)
- Excluded dates and observed minute counts — 2020-03-13 (315), 2020-03-23 (317), 2021-02-24 (55), 2021-11-04 (43), 2022-03-07 (372), 2024-03-02 (105), 2024-05-18 (105), 2025-10-21 (61), 2026-11-08 (70)
- Full local file SHA-256 — `15705e4b26960fcff96018bd66dac69debb82a3af49621d00a34b0f610077942`
