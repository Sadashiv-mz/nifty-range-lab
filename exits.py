"""Exploratory management tests on identical index entries. Never reselect the pair."""
import numpy as np
import pandas as pd
from lab import LOCAL,OUT,load
from validate import stats,select,PERIODS
from pathlib import Path
import argparse


def replay(minutes,t,target=6,at=365,breakeven=0,half=0):
    # Normalize path to R. Gap stops, limit targets, stop first if ambiguous.
    stop=-1.0
    paid=0.0
    live=1.
    p=(minutes[t.minute:at+1,:4]-t.price)*t.side/t.risk
    for o,h,l,_ in p[:-1]:
        if o<=stop:
            return paid+live*o
        if o>=target:
            return paid+live*target
        if min(h,l)<=stop:
            return paid+live*stop
        if half and live==1 and max(h,l)>=half:
            paid,live=half*.5,.5
        if max(h,l)>=target:
            return paid+live*target
        if breakeven and max(h,l)>=breakeven:
            stop=0.0  # takes effect next minute
    return paid+live*p[-1,0]


def run(path):
    d=load(path,True,all_years=True)
    idx={v:i for i,v in enumerate(d.dates)}
    t=pd.read_csv(LOCAL/'pair_total.csv')
    rows=[]
    for desc,kwargs in [('Baseline 6R',{}),('Target 2R',dict(target=2)),('Target 3R',dict(target=3)),
                        ('Target 4R',dict(target=4)),('Target 8R',dict(target=8)),('No target',dict(target=np.inf)),
                        ('Flat 15:00',dict(at=345)),('Flat 15:25',dict(at=370)),
                        ('Break-even after 1R',dict(breakeven=1)),('Break-even after 2R',dict(breakeven=2)),
                        ('Half at 2R, rest at 6R',dict(half=2)),('Half at 3R, rest at 6R',dict(half=3))]:
        trial=t.copy()
        trial['r']=[replay(d.spot[idx[r.date]],r,**kwargs) for r in t.itertuples()]
        if not kwargs:
            np.testing.assert_allclose(trial.r,t.r,atol=1e-7)
        for period,(lo,hi) in PERIODS.items():
            m=select(trial,lo,hi)
            s=stats(m)
            rows.append([desc,period,s['total'],s['dd'],s['win'],s['sl'],s['total']-m.r.nlargest(3).sum()])
    a=pd.DataFrame(rows,columns=['Exit','Period','R','Drawdown','Win%','Loss streak','Ex top 3'])
    a.to_csv(LOCAL/'management.csv',index=False)
    print(a.pivot(index='Exit',columns='Period',values='R').round(2))
    md=['# Alternative exits on the same 241 entries','',
        'Exploratory comparisons made after seeing validation results. The rules were changed one at a time. '
        'The original stop stays in place unless a break-even rule applies. A stop change takes effect the minute after the trigger. '
        'Partial exits describe fractional index exposure. Same-minute ambiguity goes to the stop. '
        'The no-target variant still uses a stop and exits at 15:20. No charges or compounding.', '',
        '| Exit | 2019–24 R | 2025–26 R | Full R | Full DD | Win % | Loss streak | 2025–26 R without top 3 |',
        '|---|---:|---:|---:|---:|---:|---:|---:|']
    for k,g in a.groupby('Exit',sort=False):
        u,v,w=g.to_numpy()
        md.append(f'| {k} | {u[2]:+.2f} | {v[2]:+.2f} | {w[2]:+.2f} | {w[3]:.2f} | {w[4]:.1f} | {w[5]} | {v[-1]:+.2f} |')
    (OUT/'exits.md').write_text(chr(10).join(md)+chr(10),encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    run(p.parse_args().directory)
