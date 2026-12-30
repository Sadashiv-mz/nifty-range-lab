"""Expanding-window check. Select from past trades only and trade the following year."""
from lab import (LOCAL, OUT, FAMILIES, STOPS, TARGETS, SIDES, boxes, memo, frame,
                 load, sides, paths, years)
from validate import combine, stats
import argparse
import numpy as np
from itertools import product
from pathlib import Path
import pandas as pd


def walk(d):
    yy=years(d)
    cache=memo(d)
    best={}
    for cfg,bs in boxes(d):
        if len(bs)<30:
            continue
        for family in ('failed','breakout'):
            for tf,stop,target in product((5,15),STOPS,TARGETS):
                t=frame(d,bs,family,tf,stop,target,cache)
                if len(t)<30:
                    continue
                day,side,push,r=[t[c].to_numpy() for c in ['day','side','push','r']]
                for which in SIDES:
                    ok=sides(side,push,which)
                    if ok.sum()<30:
                        continue
                    y=yy[day[ok]]-2019
                    cnt=np.bincount(y,minlength=8)
                    total=np.bincount(y,weights=r[ok],minlength=8)
                    for n in range(3,8):
                        if cnt[:n].min()<5 or cnt[:n].sum()<10*n or cnt[n-2:n].sum()<15:
                            continue
                        key=(2019+n,family)
                        rank=(total[:n].sum(),total[:n].mean()-total[:n].std())
                        if key not in best or rank>best[key][0]:
                            trades=t.loc[ok & (yy[day]==2019+n)].copy()
                            trades['date']=d.dates[trades.day.to_numpy(dtype=int)]
                            best[key]=(rank,trades,(*cfg,tf,stop,target,which))
    out=['# Annual reselection check','',
         'The fixed pair was chosen using all six development years. This alternative refits each January with data ending the preceding December. '
         'For each family rank by total R and break ties by the original consistency score. '
         'Require ten trades per training year on average, a minimum of five each year and 15 combined in the last two. '
         'Use only the first qualifying signal per day, with failed break first on ties. The search design was already informed by earlier studies.', '',
         'Settings show box timing, boundary, tolerance, minimum push, decision minutes, ATR stop buffer, target R and direction.', '',
         '| Year | Failed break | Confirmed break | Entries | Wins | Total R | Two-point stress R |',
         '|---|---|---|---:|---:|---:|---:|']
    ledger=[]
    for y in range(2022,2027):
        keys=['failed','breakout']
        pair=combine({k:best[y,k][1] for k in keys},keys)
        s=stats(pair)
        cfgs=[' · '.join(map(str,best[y,k][2])) for k in keys]
        out.append(f'| {y} | {cfgs[0]} | {cfgs[1]} | {s["n"]} | {s["w"]} | {s["total"]:+.2f} | {s["stress"]:+.2f} |')
        ledger.append(pair)
    s=stats(pd.concat(ledger))
    out.extend(['',f'Across five forward years the changing rules generated {s["n"]} trades, {s["w"]} wins, {s["total"]:+.2f}R and a {s["dd"]:.2f}R drawdown. '
                f'The two-point stress reduced that result to {s["stress"]:+.2f}R.',''])
    (OUT/'walk.md').write_text(chr(10).join(out),encoding='utf-8')
    print(out[-2])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    paths()
    walk(load(p.parse_args().directory,True,all_years=True))
