"""Study 009. Pre-entry rejection features, target attribution and daily rerouting."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from combine_setups import Signal, clock, route, summary
from exits import replay
from lab import boxes, entries, load
from target_conditions import write
from validate import interval, months, stats

OUT = Path("reports/009")
WINDOWS = {"full": ("2019","2026"), "early": ("2019","2024"),
           "later": ("2025","2026"), "walk": ("2022","2026")}
YEARS = {str(y): (str(y),str(y)) for y in range(2019,2027)}


def flags(s, b, completed, previous):
    # completed starts at activation and ends on the last signal candle.
    o,h,l,c = completed[-1]
    return dict(before_noon=s.minute < 165,
                immediate=len(completed) == 1 or completed[-2,3] >= b.low,
                bullish=c > o,
                top_quarter=h > l and h-c <= .25*(h-l),
                deep_close=c-b.low >= .1*(b.high-b.low),
                deep_sweep=b.low-completed[:,2].min() >= .5*b.atr,
                room=s.room(c, s.mid),
                prior_rise=b.push > 0,
                three_visits=b.nl >= 3,
                above_previous=c > previous)


def first_upper(d, b):
    f = d.spot[b.day]
    if not b.low < f[15*b.end,0] < b.high:
        return
    for i in range(b.end,22):
        _,h,l,c = d.bars[15][b.day,i]
        if l < b.low:
            return
        if h <= b.high:
            continue
        m = (i+1)*15
        s = Signal(b.day, d.dates[b.day], m, "failed", -1, f[m,0], h+.5*b.atr,
                   c, b.low, b.high, b.push)
        if s.risk < .25*b.atr or c <= b.low or c == b.high:
            return
        return s, ("inside" if c < b.high else "outside")


def build(d):
    events, floor, control = [], {}, []
    need = {"rolling13":"breakout", "rolling25":"failed"}
    for (mode, level, tol, push), group in boxes(d):
        if mode not in need or (level,tol,push) != ("wick",.2,0):
            continue
        family = need.pop(mode)
        for b in group:
            if family == "failed":
                item = first_upper(d,b)
                if item:
                    control.append(item)
            e = entries(d,b,family,15)
            if not e:
                continue
            k = b.day
            s = Signal(k,d.dates[k],e.minute,family,e.side,e.price,e.anchor-e.side*.5*b.atr,
                       d.spot[k,e.minute-1,3],b.low,b.high,b.push)
            if s.risk < .25*b.atr:
                continue
            events.append(s)
            if family == "failed" and e.side == 1:
                completed = d.bars[15][k,b.end:e.minute//15]
                floor[s.date] = flags(s,b,completed,d.a[d.base[k]-1,3])
        if not need:
            break
    return sorted(events,key=lambda s:(s.date,s.minute,s.family)), floor, control


def floor_long(s):
    return s.family == "failed" and s.side == 1


def allow(rule, values):
    if rule in ("all", "none"):
        return rule == "all"
    col, answer = rule.rsplit("_",1)
    return values[col] == (answer=="yes")


def screen(events, floor, rule):
    eligible = [s for s in events if not floor_long(s) or allow(rule,floor[s.date])]
    return [(s,k,label) for s,k,label,status in route(eligible,"add_floor") if status=="taken"]


def evaluate(d,s,k):
    r = replay(d.spot[s.day],s,target=k)
    # Classify and verify exits in price space independently of normalized replay.
    goal = s.price+s.side*k*s.risk
    f = d.spot[s.day]
    result = (f[365,0]-s.price)*s.side/s.risk
    why = "time"
    for o,h,l,_ in f[s.minute:365]:
        if (o-goal)*s.side >= 0:
            result, why = k, "target"
            break
        if (l <= s.stop if s.side==1 else h >= s.stop):
            result, why = min(-1.,(o-s.price)*s.side/s.risk), "stop"
            break
        if (h >= goal if s.side==1 else l <= goal):
            result, why = k, "target"
            break
    assert abs(result-r)<1e-7, (s.date,k,result,r)
    return dict(date=s.date, time_IST=clock(s.minute), minute=s.minute, side=s.side,
                setup=("breakout" if s.family=="breakout" else "floor" if s.side==1 else "ceiling"),
                target_R=k if np.isfinite(k) else None, reason=why, r=r, risk=s.risk, gross=r*s.risk)


def part(t,lo,hi):
    return t[t.date.str[:4].between(lo,hi)]


def measure(t):
    s = stats(t)
    r = t.r
    return {**{k:s[k] for k in ("n","w","l","flat","total","win","dd","avg","pf","sw","sl","stress")},
            "ex_top3":r.sum()-r.nlargest(3).sum(),
            "floors":int((t.setup=="floor").sum()), "breakouts":int((t.setup=="breakout").sum()),
            "ceilings":int((t.setup=="ceiling").sum())}


def why_stats(q):
    r = q.r
    return dict(**measure(q), avg_win=r[r>0].mean(), avg_loss=r[r<0].mean(),
                ex_top10=r.sum()-r.nlargest(10).sum(),
                **{f"{reason}_{key}":value for reason in ["target","stop","time"]
                   for key,value in [("n",(q.reason==reason).sum()),("R",r[q.reason==reason].sum())]})


def public(t):
    return t.drop(columns=["gross","risk"])


def attribution(d, accepted, control):
    cases = []
    for s,k,label in accepted:
        if s.family != "failed":
            continue
        targets = {"used":k, "3R":3, "6R":6, "time_or_stop":np.inf}
        if s.in_half(s.price):
            for name,p in [("mid",s.mid),("edge",s.edge)]:
                targets[name] = (p-s.price)*s.side/s.risk
        for name,multiple in targets.items():
            cases.append(dict(**evaluate(d,s,multiple),test=name,
                              pre_box_down=int(s.push<0)))
    for s,name in control:
        cases.append(dict(**evaluate(d,s,3),test="first_"+name,pre_box_down=int(s.push<0)))
    evidence = pd.DataFrame(cases)
    rows = []
    for (side,test),q in evidence.groupby(["setup","test"]):
        assert q.date.is_unique and q.date.is_monotonic_increasing
        groups = {"all":q}
        if test in ("used","3R","6R","first_inside","first_outside"):
            groups.update(before_noon=q[q.minute<165], noon_onward=q[q.minute>=165],
                          pre_down=q[q.pre_box_down==1],pre_flat_up=q[q.pre_box_down==0])
        for split,sub in groups.items():
            for period,(lo,hi) in {**WINDOWS, **YEARS}.items():
                if split!="all" and period in YEARS:
                    continue
                x = part(sub,lo,hi)
                if not x.empty:
                    rows.append(dict(side=side,test=test,group=split,period=period,**why_stats(x)))
    write(rows,OUT/"attribution.tsv")
    write(public(evidence),OUT/"exit_replays.tsv")


def equal_time(d, accepted):
    """Post-hoc check. Each trade has 30 minutes before the session cutoff."""
    rows = []
    for s,k,_ in accepted:
        if s.family != "failed" or s.side != -1:
            continue
        assert s.minute + 30 <= 365
        f = d.spot[s.day]
        for label,at in [("30min",s.minute+30),("session",365)]:
            for target,limit in [("dynamic",k),("3R",3)]:
                r = replay(f,s,target=limit,at=at)
                rows.append(dict(date=s.date,window=label,target=target,
                                 group="before_noon" if s.minute<165 else "noon_onward",
                                 setup="ceiling",r=r,risk=s.risk,gross=r*s.risk))
    frame = pd.DataFrame(rows)
    results=[]
    for (window,target,group),q in frame.groupby(["window","target","group"]):
        for period,(lo,hi) in WINDOWS.items():
            results.append(dict(window=window,target=target,group=group,period=period,
                                **measure(part(q,lo,hi))))
    write(results,OUT/"time_check.tsv")
    write(public(frame),OUT/"time_trades.tsv")


def choose(runs, through):
    scores = []
    base_count = (part(runs["all"],"2019",through).setup=="floor").sum()
    for rule,q in runs.items():
        train = part(q,"2019",through)
        count = int((train.setup=="floor").sum())
        eligible = rule in ("all","none") or 20 <= count <= base_count-20
        scores.append(dict(through=through,rule=rule,floors=count,eligible=eligible,total=train.r.sum()))
    winner = max((s for s in scores if s["eligible"]),key=lambda z:(z["total"],-z["floors"]))
    return winner["rule"],scores


def check_baselines(runs):
    old = pd.read_csv("reports/008/trades.tsv",sep="\t")
    for rule,ref in [("all","add_floor"),("none","prior_dynamic")]:
        a = old[old.strategy==ref]
        b = runs[rule]
        for key in ["date","minute","side"]:
            np.testing.assert_array_equal(a[key],b[key])
        np.testing.assert_allclose(a.candidate_R,b.r,rtol=0,atol=1e-7)


def run(directory):
    d = load(directory,True,all_years=True)
    assert d.audit["sha256"] == json.loads(Path("reports/003/validation-input.json").read_text())["sha256"]
    assert len(d.dates)==1969
    events,floor,control = build(d)
    rules = ["none","all"]+[col+"_"+a for col in next(iter(floor.values())) for a in ("yes","no")]
    picks = {rule:screen(events,floor,rule) for rule in rules}
    runs = {}
    for rule,orders in picks.items():
        q = pd.DataFrame([evaluate(d,s,k) for s,k,_ in orders])
        assert q.date.is_unique and q.date.is_monotonic_increasing
        runs[rule] = q
    check_baselines(runs)
    attribution(d,picks["all"],control)
    equal_time(d,picks["all"])
    winner,_ = choose(runs,"2024")
    wf,choices,ranks = [],[],[]
    for year in range(2022,2027):
        rule,rows = choose(runs,str(year-1))
        ranks.extend([dict(**r,chosen=r["rule"]==rule) for r in rows])
        choices.append(dict(year=year,through=year-1,rule=rule))
        wf.append(part(runs[rule],str(year),str(year)).assign(applied=rule))
    for name,q in runs.items():
        q["applied"]=name
    runs["selected"] = runs[winner]
    runs["annual"] = pd.concat(wf,ignore_index=True)
    rows, ledgers, cal, paired, floors = [],[],[],[],[]
    for rule,t in runs.items():
        assert t.date.is_unique and t.date.is_monotonic_increasing
        ledgers.append(public(t).assign(rule=rule))
        start = "2022" if rule=="annual" else "2019"
        for period,(lo,hi) in {**WINDOWS,**YEARS}.items():
            if lo < start:
                continue
            q=part(t,lo,hi)
            rows.append(dict(rule=rule,period=period,**measure(q)))
            longs = q[q.setup=="floor"]
            if not longs.empty:
                floors.append(dict(rule=rule,period=period,**measure(longs)))
            if rule in ("selected","annual","prior_rise_no") and period in WINDOWS:
                for ref in ("all","none"):
                    delta = months(q,lo,hi)-months(part(runs[ref],lo,hi),lo,hi)
                    a,b=interval(delta)
                    paired.append(dict(rule=rule,period=period,vs=ref,delta=delta.sum(),low=a,high=b))
        if rule in ("all","none","selected","annual","prior_rise_no"):
            for key in pd.period_range(start+"-01","2026-12",freq="M").astype(str):
                cal.append(dict(rule=rule,month=key,**measure(t[t.date.str.startswith(key)])))
    trace = []
    taken = {s.date for s,k,_ in picks[winner] if floor_long(s)}
    for s in events:
        if floor_long(s):
            f=floor[s.date]
            trace.append(dict(date=s.date,time_IST=clock(s.minute),**{k:int(v) for k,v in f.items()},
                              chosen_rule=winner,passes_rule=int(allow(winner,f)),
                              valid_open=int(s.in_half(s.price)),taken=int(s.date in taken)))
    write(trace,OUT/"floor_signals.tsv")
    write(rows,OUT/"comparison.tsv")
    write(floors,OUT/"floor_only.tsv")
    write(pd.concat(ledgers,ignore_index=True),OUT/"trades.tsv")
    write(choices,OUT/"annual_choices.tsv")
    write(ranks,OUT/"training.tsv")
    write(cal,OUT/"months.tsv")
    write(paired,OUT/"paired.tsv")
    print("2019-24 selection",winner)
    print(pd.DataFrame(choices).to_string(index=False))
    print(pd.DataFrame(rows).query("rule in ['selected','annual','all','none'] and period in ['early','later','full','walk']").round(3).to_string(index=False))


if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    run(p.parse_args().directory)
