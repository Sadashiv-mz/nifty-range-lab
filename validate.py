"""Apply the frozen settings, account for overlaps and calculate research metrics."""
from lab import (OUT, LOCAL, FAMILIES, KEYS, Entry, boxes, frame, load, memo, sides,
                 paths, outcome, entries)
import numpy as np
import pandas as pd
import json
import argparse

COMBOS={'pair':['failed','breakout'],'pair_total':['failed_total','breakout_total'],
        'all':['failed','breakout','range']}
PERIODS={'dev':('2019','2024'),'test':('2025','2026'),'full':('2019','2026')}


def picks():
    return json.loads((OUT/'frozen.json').read_text())


def combine(frames,names):
    z=pd.concat([frames[k] for k in names],ignore_index=True)
    return z.sort_values(['date','minute'],kind='stable').drop_duplicates('date').reset_index(drop=True)


def evaluate(d):
    cache=memo(d)
    selected=picks()
    signals={}
    dates={}
    for config,bs in boxes(d):
        for name,p in selected.items():
            if tuple(p[k] for k in KEYS[:4])!=config:
                continue
            dates[name]=set(d.dates[b.day] for b in bs)
            cols=[p[k] for k in ['family','tf','stop','target']]
            q=frame(d,bs,*cols,cache)
            q=q.loc[sides(q.side,q.push,p['side'])].copy()
            q['date']=d.dates[q.day.to_numpy(dtype=int)]
            q['source']=name
            q['width']=(q.high-q.low)/q.atr
            q['planned']=np.where(p['target']==0,(q.high-q.low)/q.risk,p['target'])
            q['delayed']=np.nan
            if p['family']!='range':
                by_day={b.day:b for b in bs}
                for i,t in q.iterrows():
                    e=entries(d,by_day[t.day],*cols[:2])
                    f=d.spot[t.day]
                    m=e.minute+1
                    delayed=Entry(m,e.side,f[m,0],e.anchor,0)
                    v=outcome(f,delayed,by_day[t.day].atr,*cols[2:])
                    q.at[i,'delayed']=v[-1] if v else 0
            signals[name]=q
    for name,keys in COMBOS.items():
        signals[name]=combine(signals,keys)
        dates[name]=set.union(*(dates[k] for k in keys))
    return signals,dates


def streak(which):
    best=run=0
    for x in which:
        run=run+1 if x else 0
        best=max(run,best)
    return best


def stats(t):
    r=np.asarray(t.r,float)
    up,down=r[r>0],r[r<0]
    equity=np.r_[0,r.cumsum()]
    dd=(np.maximum.accumulate(equity)-equity).max()
    return dict(n=len(r),w=len(up),l=len(down),flat=len(r)-len(up)-len(down),
                win=100*len(up)/len(r) if len(r) else 0,points=t.gross.sum(),stress=((t.gross-2)/t.risk).sum(),
                total=r.sum(),avg=r.mean() if len(r) else 0,dd=dd,sw=streak(r>0),sl=streak(r<0),
                payoff=-up.mean()/down.mean() if len(up) and len(down) else np.nan,
                pf=-up.sum()/down.sum() if len(down) else np.nan)


def months(t,lo,hi):
    return t.groupby(t.date.str[:7]).r.sum().reindex(
        pd.period_range(lo+'-01',hi+'-12',freq='M').astype(str),fill_value=0)


def interval(m):
    # Three-month circular blocks preserve some dependence between adjacent months.
    x=np.asarray(m,float)
    starts=np.random.default_rng(3109).integers(0,len(x),size=(10000,len(x)//3))
    sums=sum(x[(starts+j)%len(x)] for j in range(3)).sum(1)
    return np.quantile(sums,[.025,.975])


def select(t,lo,hi):
    return t[t.date.str[:4].between(lo,hi)]


def run(path):
    paths()
    frames,days={},{}
    for test in (False,True):
        d=load(path,test)
        sig,dates=evaluate(d)
        print('Index sessions',len(d.dates))
        (OUT/('validation-input.json' if test else 'development-input.json')).write_text(json.dumps(d.audit,indent=2)+'\n')
        for k in sig:
            frames.setdefault(k,[]).append(sig[k])
            days.setdefault(k,set()).update(dates[k])
    records=[]
    for name,blocks in frames.items():
        t=pd.concat(blocks,ignore_index=True).sort_values('date')
        assert not t.date.duplicated().any()
        t.to_csv(LOCAL/(name+'.csv'),index=False)
        pd.Series(sorted(days[name])).to_csv(LOCAL/(name+'-boxes.csv'),index=False,header=False)
        for period,(lo,hi) in PERIODS.items():
            part=select(t,lo,hi)
            m=months(part,lo,hi)
            low,high=interval(m)
            records.append(dict(name=name,period=period,boxes=sum(lo<=d[:4]<=hi for d in days[name]),
                                **stats(part),pos=(m>0).sum(),zero=(m==0).sum(),lower=low,upper=high))
    summary=pd.DataFrame(records)
    summary.to_csv(LOCAL/'summary.csv',index=False)
    print(summary.round(2).to_string(index=False))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=__import__('pathlib').Path)
    run(p.parse_args().directory)
