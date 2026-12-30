"""Count shapes independently of the preceding trend. No profit optimization."""
from pathlib import Path
import argparse
from collections import Counter
from study import read_days, visits, Box, signal


def shape(bars, end, fraction=.10, trim=1):
    start = end-13
    pause = bars[start:end]
    floor = sorted(b.l for b in pause)[trim]
    ceiling = sorted((b.h for b in pause), reverse=True)[trim]
    tol = (ceiling-floor)*fraction
    if (tol <= 0 or any(not floor <= b.c <= ceiling or
                        (b.l <= floor+tol and b.h >= ceiling-tol) for b in pause)):
        return None
    lows = visits(pause, floor, ceiling, tol, True)
    highs = visits(pause, floor, ceiling, tol, False)
    if max(len(lows),len(highs)) < 3:
        return None
    return Box(start,end,floor,ceiling,lows,highs,3)


def count(days, first, fraction=.10, trim=1):
    totals = Counter()
    for bars, _ in days.values():
        for end in range(first,len(bars)+1):
            box = shape(bars,end,fraction,trim)
            if box:
                totals['boxes'] += 1
                totals['late'] += end >= 24
                totals[signal(bars,box)[0]] += 1
                break
    return totals


def report(path,out):
    days, _, _ = read_days(path)
    lines = ['# 002 · How often do three tests occur without a mandatory push?', '',
             'Nifty 50 spot · 2019–2024 · 13 completed candles · three visits and three midpoint returns', '',
             'This is a diagnostic. Removing the preceding move changes the definition of P and b. '
             'We count shapes and possible entries only. We do not select a strategy by profit.', '',
             'The first row preserves the same eligible times as study 001 and removes both the four-bar move threshold and its midpoint condition. '
             'The next row also permits a pause starting at the open. Later rows vary one rule relative to that earlier start.', '',
             '| Variant | Sessions with a box | Too late to enter | Same candle | Next candle | Total entries |',
             '|---|---:|---:|---:|---:|---:|']
    for label, first, fraction, trim in [
        ('No push, earliest 13:30',17,.10,1), ('No push, earliest 12:30',13,.10,1),
        ('12:30, outer wicks',13,.10,0), ('12:30, 15% bands',13,.15,1), ('12:30, 20% bands',13,.20,1)]:
        s=count(days,first,fraction,trim)
        lines.append(f'| {label} | {s["boxes"]} | {s["late"]} | {s["same candle"]} | {s["next candle"]} | {s["same candle"]+s["next candle"]} |')
    lines.extend(['', f'One frozen box at most per day across {len(days):,} complete sessions. '
                  'A confirmation at 15:15 or later leaves no time for both a breach candle and an entry at the next open. '
                  'The first breach and subsequent entry rules match study 001. Wider bands also change the candle exclusion rule.', ''])
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(chr(10).join(lines),encoding='utf-8')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path,nargs='?',default=Path('data/nifty50_1m.csv'))
    p.add_argument('--out',type=Path,default=Path('reports/002/results.md'))
    a=p.parse_args()
    report(a.file,a.out)
