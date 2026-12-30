"""Study 003. Run offline, once for development, then once for frozen validation."""
import argparse
import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

OUT = Path('reports/003')
LOCAL = Path('data/index003')
FAMILIES = ('range', 'failed', 'breakout')
MODES = {'same8':(8,8), 'same13':(13,13), 'rolling13':(13,0),
         'rolling25':(25,0), 'prior13':(13,0), 'prior25':(25,0)}
# Last two variants freeze yesterday's closing box and never form another intraday.
LEVELS = ('wick', 'body', 'cluster')
TOLS = (.10, .20)
PUSHES = (0,1.5,2.5)
STOPS = (.5,1,1.5)
TARGETS = (1.5,2,3,4,6)
SIDES = ('both','long','short','with','against')


def load(path, test, all_years=False):
    file = path / 'nifty50_1m.csv'
    audit = {'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}
    df = pd.read_csv(file)
    t = pd.to_datetime(df.datetime).dt.tz_convert('Asia/Kolkata')
    if t.duplicated().any() or not t.is_monotonic_increasing:
        raise ValueError('Invalid minute sequence')
    df.index = t
    # 2018 provides warmup only. Prior bars in validation are history, never future.
    df = df.loc['2018-11':'2026' if test else '2024']
    if not df.contract.eq('NSE:NIFTY50-INDEX').all():
        raise ValueError('Wrong spot symbol')
    v = df[['open','high','low','close']].to_numpy(float)
    o,h,l,c = v.T
    if not np.isfinite(v).all() or (l<=0).any() or (l>np.minimum(o,c)).any() or (h<np.maximum(o,c)).any():
        raise ValueError('Invalid OHLC')
    offset = (df.index.hour*60 + df.index.minute - 555).to_numpy()
    date = df.index.strftime('%Y-%m-%d').to_numpy()
    if df.index.second.any():
        raise ValueError('Non-minute timestamps')
    raw = {date[i]:v[i:i+375] for i in np.flatnonzero(offset==0)
                if i+374<len(v) and date[i+374]==date[i] and
                np.array_equal(offset[i:i+375],np.arange(375))}
    dates = sorted(raw)
    start = '2025' if test and not all_years else '2019'
    eligible = np.array([i for i,d in enumerate(dates) if d>=start and i>=3])
    audit['sessions'] = len(eligible)
    audit['excluded'] = sorted(set(date[date>=start])-set(dates))
    m = np.stack([raw[d] for d in dates])
    def aggregate(n):
        z = m.reshape(len(m),-1,n,4)
        return np.stack([z[:,:,0,0],z[:,:,:,1].max(2),z[:,:,:,2].min(2),z[:,:,-1,3]],axis=2)
    a = aggregate(15).reshape(-1,4)
    o,h,l,c = a.T
    tr = np.maximum(h,np.roll(c,1))-np.minimum(l,np.roll(c,1))
    atr = pd.Series(tr).rolling(14).mean().to_numpy()
    return SimpleNamespace(a=a, atr=atr, spot=m[eligible], bars={n:aggregate(n)[eligible] for n in (5,15)},
                           dates=np.array(dates)[eligible], base=eligible*25,audit=audit)


def clusters(values,band,low):
    # Each observed extreme is a possible centre. Count neighbors inside the band.
    # A tie goes to the outermost candidate. Use median of the winning neighborhood.
    s = np.sort(values,axis=1)
    if not low:
        s = s[:,::-1]
    weights = np.stack([(abs(s-v[:,None])<=band[:,None]).sum(1) for v in s.T],axis=1)
    centre = s[np.arange(len(s)),weights.argmax(1)]
    return np.nanmedian(np.where(abs(s-centre[:,None])<=band[:,None],s,np.nan),axis=1)


def touches(extreme,closes,edge,width,tol,sign):
    # Count one visit only after a later close has moved 35% back into the range.
    hits = np.zeros(len(edge),dtype=int)
    waiting = np.zeros(len(edge),dtype=bool)
    for e,c in zip(extreme.T,closes.T):
        done = waiting & ((c-edge)*sign>=.35*width)
        hits += done
        waiting = (waiting & ~done) | (~waiting & (abs(e-edge)<=tol*width+1e-8))
    return hits


@dataclass(frozen=True)
class Box:
    day:int
    end:int
    low:float
    high:float
    atr:float
    push:float
    nl:int
    nh:int


def boxes(d):
    for n in (8,13,25):
        times = np.arange(22)
        end = (d.base[:,None]+times).ravel()
        ix = end[:,None]+np.arange(-n,0)
        o,h,l,c = d.a[ix].transpose(2,0,1)
        p = end-n
        push = (d.a[p-1,3]-d.a[p-4,0])/d.atr[p-5]
        atr = d.atr[end-1]
        span = h.max(1)-l.min(1)
        for method in LEVELS:
            if method=='wick':
                lo,hi = l.min(1),h.max(1)
            elif method=='body':
                lo,hi = np.minimum(o,c).min(1),np.maximum(o,c).max(1)
            else:
                lo,hi = clusters(l,.12*span,True),clusters(h,.12*span,False)
            width = hi-lo
            inside = ((c>=lo[:,None]) & (c<=hi[:,None])).mean(1)
            base = (width>=1.25*atr)&(width<=6*atr)&(inside>=.8)&(c[:,-1]>lo)&(c[:,-1]<hi)
            for tol in TOLS:
                nl = touches(l,c,lo,width,tol,1)
                nh = touches(h,c,hi,width,tol,-1)
                valid = base & (np.maximum(nl,nh)>=3) & (np.minimum(nl,nh)>=1)
                for mode,(length,earliest) in MODES.items():
                    if n!=length:
                        continue
                    for minimum in PUSHES:
                        mask = (valid & (abs(push)>=minimum)).reshape(-1,len(times)).copy()
                        mask[:,:earliest]=False
                        if mode.startswith('prior'):
                            mask[:,1:]=False
                        chosen = np.flatnonzero(mask.any(1))
                        t = mask[chosen].argmax(1)
                        j = chosen*len(times)+t
                        yield (mode,method,tol,minimum), [
                            Box(int(k),int(when),float(lo[i]),float(hi[i]),float(atr[i]),
                                float(push[i]),int(nl[i]),int(nh[i]))
                            for k,when,i in zip(chosen,t,j)]


@dataclass(frozen=True)
class Entry:
    minute:int
    side:int
    price:float
    anchor:float
    other:float


def entries(d,b,family,tf):
    # Qualifying boxes require an inside open on activation.
    k = b.day
    i = b.end*15
    lo,hi = b.low,b.high
    f = d.spot[k]
    if not lo<d.spot[k,i,0]<hi:
        return None
    if family=='range':
        # Wait one full minute to activate at the open.
        j = max(1,i)
        low,high = lo,hi
        if not low < f[j-1,3] < high:
            return None
        # First trade-through only. A gap through a limit pays the limit, no price improvement.
        hit = np.flatnonzero((f[j:345,2]<low)|(f[j:345,1]>high))
        if not len(hit):
            return None
        t = j+int(hit[0])
        if (f[t,2]<low and f[t,1]>high):
            return None
        side = 1 if f[t,2]<low else -1
        price = low if side==1 else high
        return Entry(t,side,price,price,high if side==1 else low)
    bars = d.bars[tf][k]
    for q in range(i//tf,345//tf):
        o,h,l,c = bars[q]
        if l>=lo and h<=hi:
            continue
        if h>hi and l<lo:
            return None
        up = h>hi
        if family=='failed':
            side = -1 if up else 1
            if not lo<c<hi:
                if not (c>hi if up else c<lo) or q+1>=345//tf:
                    return None
                q+=1
                _,h2,l2,c2=bars[q]
                if not lo<c2<hi or (l2<lo if up else h2>hi):
                    return None
                h,l=max(h,h2),min(l,l2)
            anchor = h if up else l
        else:
            if lo<=c<=hi:
                continue
            side = 1 if up else -1
            edge = hi if up else lo
            for r in range(q+1,min(q+4,345//tf-1)):
                _,rh,rl,rc = bars[r]
                if (rc-edge)*side < 0:
                    return None
                if (rl<=edge+.1*b.atr if up else rh>=edge-.1*b.atr):
                    if (bars[r+1,3]-c)*side<=0:
                        return None
                    q=r+1
                    anchor = min(rl,edge) if up else max(rh,edge)
                    break
            else:
                return None
        t = (q+1)*tf
        if t>=345:
            return None
        return Entry(t,side,f[t,0],anchor,0)
    return None


def outcome(f,e,atr,stop_mult,target):
    s,p,j = e.side,e.price,e.minute
    stop = e.anchor-s*atr*stop_mult
    risk = (p-stop)*s
    if risk<.25*atr:
        return None
    level = e.other if target==0 else p+s*risk*target
    # Flatten at 15:20. Trigger minute is included for stops. No limit-entry
    # target credit on that minute, since its extreme could precede entry.
    a = f[j:365]
    stops = np.flatnonzero(a[:,2]<=stop if s==1 else a[:,1]>=stop)
    hits = np.flatnonzero(a[:,1]>=level if s==1 else a[:,2]<=level)
    if target==0 and len(hits) and hits[0]==0:
        hits = hits[1:]
    x = j+int(stops[0]) if len(stops) else 365
    y = j+int(hits[0]) if len(hits) else 365
    t=min(x,y)
    if t==365:
        price,why=f[t,0],'time'
    elif y<x or (y==x and (f[t,0]-level)*s>=0):
        price,why=level,'target'
    else:
        price,why=(min(f[t,0],stop) if s==1 else max(f[t,0],stop)),'stop'
    gross=(price-p)*s
    return (t,why,risk,gross,gross/risk)


def frame(d,boxes_,family,tf,stop,target,cache):
    rows=[]
    for b in boxes_:
        ans = cache(b,family,tf,stop,target)
        if ans is None:
            continue
        e,(exit_m,reason,risk,gross,r)=ans
        rows.append((b.day,b.end,b.push,b.nl,b.nh,e.minute,e.side,exit_m,reason,
                     risk,gross,r,b.low,b.high,b.atr,e.price))
    return pd.DataFrame(rows,columns='day end push nl nh minute side exit reason risk gross r low high atr price'.split())


def memo(d):
    @lru_cache(maxsize=30000)
    def order(b,family,tf):
        return entries(d,b,family,tf)
    @lru_cache(maxsize=120000)
    def cache(b,family,tf,stop,target):
        e=order(b,family,tf)
        if e is not None:
            x=outcome(d.spot[b.day],e,b.atr,stop,target)
            if x:
                return e,x
    return cache


def sides(side,push,which):
    if which=='both':
        return np.ones(len(side),bool)
    if which in ('long','short'):
        return side==(1 if which=='long' else -1)
    return side*push>0 if which=='with' else side*push<0


def years(d):
    return np.array([int(date[:4]) for date in d.dates])


def score(r,year):
    count=np.bincount(year-2019,minlength=6)
    totals=np.bincount(year-2019,weights=r,minlength=6)
    # Higher scores reward repeated yearly results, penalizing unstable annual P&L.
    return (len(r)>=60 and count.min()>=5 and count[-2:].sum()>=15,
            totals.mean()-totals.std(),totals[:4].sum(),totals[4:].sum(),(totals>0).sum())


def sweep(d):
    cache=memo(d)
    yy=years(d)
    rows=[]
    for config,bs in boxes(d):
        if not bs:
            continue
        for family in FAMILIES:
            for tf,stop,target in product((15,) if family=='range' else (5,15),
                                          STOPS,(0,) if family=='range' else TARGETS):
                a=frame(d,bs,family,tf,stop,target,cache)
                if not len(a):
                    continue
                day,side,push,r,risk,gross=[a[c].to_numpy() for c in ['day','side','push','r','risk','gross']]
                for which in SIDES:
                    ix=sides(side,push,which)
                    if not ix.any():
                        continue
                    z=r[ix]
                    eligible,rank,early,late,positive=score(z,yy[day[ix]])
                    rows.append((*config,family,tf,stop,target,which,len(bs),len(z),int((z>0).sum()),
                                 float(((gross[ix]-2)/risk[ix]).sum()),z.sum(),early,late,positive,eligible,rank))
    return pd.DataFrame(rows,columns='mode level tol push family tf stop target side boxes n wins stress total early late positive eligible score'.split())


KEYS='mode level tol push family tf stop target side'.split()


def develop(d):
    grid=sweep(d)
    grid.to_csv(LOCAL/'grid.csv',index=False)
    picks={}
    for name in FAMILIES:
        part=grid[grid.family==name]
        eligible=part[part.eligible]
        if eligible.empty:
            raise ValueError('Too few samples '+name)
        choice=eligible.sort_values(['score','total'],ascending=False).iloc[0]
        picks[name]=choice[KEYS].to_dict()
        picks[name+'_total']=eligible.sort_values(['total','score'],ascending=False).iloc[0][KEYS].to_dict()
        print(name, 'eligible',len(eligible),'of',len(part),'positive',sum(eligible.total>0))
        print(eligible.nlargest(3,'score').to_string(index=False))
        print('Top stress',eligible.nlargest(1,'stress').to_string(index=False))
    (OUT/'frozen.json').write_text(json.dumps(picks,indent=2)+'\n')
    print(d.audit)


def paths():
    LOCAL.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    args=p.parse_args()
    paths()
    develop(load(args.directory,False))
