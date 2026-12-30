"""Offline Nifty spot range study. Inputs are start-stamped one-minute OHLC in IST."""
import argparse
from collections import Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path
from typing import NamedTuple

import pandas as pd
import numpy as np


class Bar(NamedTuple):
    o: float
    h: float
    l: float
    c: float


@dataclass(frozen=True)
class Rules:
    pause: int = 13
    tolerance: float = 0.10
    push_ratio: float = 2
    visits: int = 3
    trim: int = 1


@dataclass(frozen=True)
class Box:
    start: int
    end: int  # exclusive, the first bar that can signal
    floor: float
    ceiling: float
    lows: tuple
    highs: tuple
    required: int

    def inside(self, p):
        return self.floor < p < self.ceiling


def read_days(path):
    df = pd.read_csv(path, usecols=['datetime', 'open', 'high', 'low', 'close', 'contract'])
    if not df.contract.eq('NSE:NIFTY50-INDEX').all():
        raise ValueError('Expected a Nifty 50 spot file')
    ts = pd.to_datetime(df.datetime)
    if ts.isna().any() or ts.dt.tz is None:
        raise ValueError('Require timestamps with an explicit timezone')
    df.index = ts.dt.tz_convert('Asia/Kolkata')
    df = df.loc['2019':'2026'] if df.index.is_monotonic_increasing else df.sort_index().loc['2019':'2026']
    if not df.index.is_unique:
        raise ValueError('Duplicate timestamps')
    df = df[['open', 'high', 'low', 'close']]
    a = df.to_numpy(dtype=float)
    o, h, l, c = a.T
    if (not np.isfinite(a).all() or (l <= 0).any() or
            (l > np.minimum(o, c)).any() or (h < np.maximum(o, c)).any()):
        raise ValueError('Invalid OHLC')
    excluded, counts, days = {}, Counter(), {}
    expected = pd.timedelta_range('09:15:00', periods=375, freq='min')
    for day, frame in df.groupby(df.index.normalize()):
        date = day.date().isoformat()
        if not frame.index.equals(day + expected):
            excluded[date] = len(frame)
            continue
        counts[day.year] += 1
        if day.year <= 2024:
            m = frame.to_numpy(dtype=float)
            blocks = m.reshape(25, 15, 4)
            bars = [Bar(float(b[0, 0]), float(b[:, 1].max()), float(b[:, 2].min()),
                        float(b[-1, 3])) for b in blocks]
            days[date] = (bars, m)
    if not days:
        raise ValueError('No complete development sessions')
    return days, counts, excluded


def visits(bars, floor, ceiling, tol, low):
    mid = (floor + ceiling) / 2
    waiting, hits = None, []
    for i, b in enumerate(bars):
        if waiting is not None:
            if (b.c >= mid if low else b.c <= mid):
                hits.append(waiting)
                waiting = None
        elif abs((b.l - floor) if low else (b.h - ceiling)) <= tol + 1e-9:
            waiting = i
    return tuple(hits)


def detect(bars, rules=Rules(), stats=None):
    stats = Counter() if stats is None else stats
    for end in range(4 + rules.pause, len(bars) + 1):
        start = end - rules.pause
        pause = bars[start:end]
        stats['windows'] += 1
        floor = sorted(b.l for b in pause)[rules.trim]
        ceiling = sorted((b.h for b in pause), reverse=True)[rules.trim]
        width = ceiling - floor
        if width <= 0 or any(b.c < floor or b.c > ceiling for b in pause):
            continue
        stats['contained'] += 1
        last = bars[start-1].c
        push = last - bars[start-4].o
        if abs(push) < rules.push_ratio * width or push * (last - (floor+ceiling)/2) < 0:
            continue
        stats['push'] += 1
        tol = width * rules.tolerance
        if any(b.l <= floor + tol and b.h >= ceiling - tol for b in pause):
            continue
        stats['unambiguous'] += 1
        lows = visits(pause, floor, ceiling, tol, True)
        highs = visits(pause, floor, ceiling, tol, False)
        stats['max_visits_' + str(max(len(lows), len(highs)))] += 1
        if max(len(lows), len(highs)) >= rules.visits:
            stats['boxes'] += 1
            return Box(start, end, floor, ceiling, lows, highs, rules.visits)
    return None


def signal(bars, box):
    for i in range(box.end, len(bars)):
        b = bars[i]
        down, up = b.l < box.floor, b.h > box.ceiling
        if not (down or up):
            continue
        if down and up or not box.inside(b.o):
            return 'ambiguous or gap', None
        if len(box.lows if down else box.highs) < box.required:
            return 'opposite edge', None
        j = i
        if not box.inside(b.c):
            if b.c in (box.floor, box.ceiling) or i+1 >= len(bars):
                return 'no return', None
            j += 1
            r = bars[j]
            if not box.inside(r.c) or (r.h > box.ceiling if down else r.l < box.floor):
                return 'no return', None
        if j+1 >= len(bars) or not box.inside(bars[j+1].o):
            return 'no entry', None
        stop = min(b.l, bars[j].l)-1 if down else max(b.h, bars[j].h)+1
        return ('same candle' if j == i else 'next candle'), (j+1, 1 if down else -1, stop)
    return 'no breach', None


def replay(minutes, order):
    k, direction, stop = order
    entry = float(minutes[15*k, 0])
    risk = direction * (entry-stop)
    if risk <= 0:
        raise ValueError('Invalid stop')
    target = entry + 3 * direction * risk
    for i, (o, h, l, c) in enumerate(minutes[15*k:], start=15*k):
        if direction*(o-stop) <= 0:
            price, reason = o, 'stop at open'
        elif direction*(o-target) >= 0:
            price, reason = target, 'target'
        elif (l <= stop if direction == 1 else h >= stop):
            price, reason = stop, 'stop'
        elif (h >= target if direction == 1 else l <= target):
            price, reason = target, 'target'
        else:
            continue
        break
    else:
        price, reason = minutes[-1, 3], 'session close'
    points = float(direction * (price-entry))
    return dict(entry=k, direction=direction, exit_min=i, reason=reason,
                points=points, r=points/risk, risk=risk)


def run(days, rules):
    stats, reasons, boxes, trades = Counter(), Counter(), {}, []
    for date, (bars, minutes) in days.items():
        box = detect(bars, rules, stats)
        if box is None:
            continue
        boxes[date] = box
        why, order = signal(bars, box)
        reasons[why] += 1
        if order:
            trades.append(dict(date=date, pattern=why, **replay(minutes, order)))
    return stats, reasons, boxes, trades


def report(path, out):
    from figures import chart
    days, counts, excluded = read_days(path)
    out.mkdir(exist_ok=True, parents=True)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    stats, reasons, boxes, trades = run(days, Rules())
    lines = ['# 001 · How often does the original box appear?', '',
             'Nifty 50 spot · 2019–2024 · 15-minute decisions · one-minute exit replay', '',
             f'**Complete sessions — {len(days):,} · Confirmed boxes — {len(boxes)} · '
             f'Eligible failed-break entries — {len(trades)}**', '',
             'The first qualifying box ends the search for that date, even at the closing bell. '
             'A box is a pattern, not necessarily a trade. The first breach consumes the box.', '',
             '## What limits the sample?', '',
             '| Sequential filter | Windows left |', '|---|---:|']
    for key, title in [('windows', 'Scanned before stopping'), ('contained', 'Positive width and all closes inside'),
                       ('push', 'Four-bar push and midpoint condition'),
                       ('unambiguous', 'No candle spans both bands'), ('boxes', 'Three separate visits on one side')]:
        lines.append(f'| {title} | {stats[key]:,} |')
    lines.extend(['', 'Overlapping windows are dependent. The following counts use dates, one box at most per day.', '',
                  '| Year | Complete sessions | Boxes | Entries |','|---|---:|---:|---:|'])
    for y in range(2019, 2025):
        lines.append(f'| {y} | {counts[y]} | {sum(d.startswith(str(y)) for d in boxes)} | '
                     f'{sum(t["date"].startswith(str(y)) for t in trades)} |')
    lines.extend(['', '### First breach outcomes', ''])
    for why in ['no breach','ambiguous or gap','opposite edge','no return','no entry','same candle','next candle']:
        lines.append(f'- {why.capitalize()} — {reasons[why]}')
    lines.extend(['', 'The last two categories are entries. An opening price on a boundary is treated as outside for signal and entry eligibility. '
                  'A later close must reach the midpoint to complete each visit, including the third.', ''])
    if trades:
        lines.extend(['## Baseline diagnostics', '',
                      '| Day | Side | Return | Exit | Gross spot points | R |', '|---|---|---|---|---:|---:|'])
        for t in trades:
            lines.append(f'| {t["date"]} | {"Long" if t["direction"] == 1 else "Short"} | {t["pattern"]} | {t["reason"]} | {t["points"]:.2f} | {t["r"]:.2f} |')
        lines.extend(['', 'Entry at next bar open. One point beyond the breach extreme for the stop. '
                      'A target gap fills at the target, a stop gap at the open. Stop first on ambiguous minutes. '
                      '3R target or final session close. These simulated index moves exclude costs and do not establish an executable return.', ''])
    if boxes:
        date = trades[0]['date'] if trades else next(iter(boxes))
        chart(out / 'first-example.svg', date, days[date][0], boxes[date], signal(days[date][0], boxes[date])[0])
        lines.extend(['## Chart review', '', 'First eligible entry in chronological order, or first confirmed box if there are no entries.', '',
                      '![Example with frozen boundaries and separate tests](first-example.svg)', ''])
    lines.extend(['## One change at a time', '',
                  'These are exploratory counts. All other baseline rules stay fixed. A larger sample does not imply better trades.', '',
                  '| Variation | Windows scanned | Boxes | Same candle | Next candle | Entries |', '|---|---:|---:|---:|---:|---:|'])
    for label, rule in [('Original', Rules()), ('8-bar pause', Rules(pause=8)), ('10-bar pause', Rules(pause=10)),
                        ('16-bar pause', Rules(pause=16)), ('1× push', Rules(push_ratio=1)),
                        ('1.5× push', Rules(push_ratio=1.5)), ('15% tolerance', Rules(tolerance=.15)),
                        ('20% tolerance', Rules(tolerance=.2)), ('Two visits', Rules(visits=2)),
                        ('Outer wicks', Rules(trim=0))]:
        s, r, b, t = run(days, rule)
        lines.append(f'| {label} | {s["windows"]} | {len(b)} | {r["same candle"]} | {r["next candle"]} | {len(t)} |')
    lines.extend(['', 'Wider tolerance can exclude additional candles under the rule against touching both bands. '
                  'It can also merge visits. The tolerance comparison cannot isolate the effect of proximity alone.', '',
                  '## Input audit', '',
                  'Existing local FYERS archive, NSE NIFTY50-INDEX, start-stamped minutes. No broker requests. '
                  'Only sessions with exactly 375 minutes from 09:15 to 15:29 IST are retained. '
                  'Entirely absent days are indistinguishable from holidays without an exchange calendar. '
                  'Volume is unused. No retrospective filling.', '',
                  f'- Complete 2019–2024 sessions — {len(days):,}',
                  f'- Complete 2025–2026 sessions — {counts[2025]+counts[2026]:,} (quality check only)',
                  '- Excluded dates and observed minute counts — ' + ', '.join(f'{d} ({n})' for d,n in excluded.items()),
                  f'- Full local file SHA-256 — `{digest}`', ''])
    (out/'results.md').write_text(chr(10).join(lines), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, nargs='?', default=Path('data/nifty50_1m.csv'))
    parser.add_argument('--out', type=Path, default=Path('reports/001'))
    args = parser.parse_args()
    report(args.file, args.out)
