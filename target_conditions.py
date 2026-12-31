"""Rebuild studies 006 and 007 locally from the study 003 spot input."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from exits import replay
from lab import boxes, load, frame, memo
from validate import combine, interval, months, stats

OUT = Path("reports/006")
MR = Path("reports/007")


def write(rows, path):
    pd.DataFrame(rows).to_csv(path, sep="\t", index=False, float_format="%.7f", na_rep="NA", lineterminator="\n")


def signals(data):
    cache = memo(data)
    wanted = {"rolling25": "failed", "rolling13": "breakout"}
    found = {}
    for (mode, level, tol, push), group in boxes(data):
        if mode in wanted and (level, tol, push) == ("wick", .2, 0):
            family = wanted[mode]
            t = frame(data, group, family, 15, .5, 6, cache)
            t["date"] = data.dates[t.day]
            t["source"] = family
            found[family] = t
            if len(found) == 2:
                break
    both = found["failed"]
    found["failed"] = both[both.side == -1]
    return combine(found, ["failed", "breakout"]), both


def conditions(bars, atr, today_open, setup, side, minute, lo, hi, frozen, nl, nh, push, stop):
    """Only the last four completed bars and previously observed values enter."""
    o, h, l, c = bars[-1]
    confirmed = setup == "breakout"
    upper = (side == 1) == confirmed
    return {
        "before_noon": minute < 165,
        "confirmed": confirmed,
        "width_le_4": hi - lo <= 4 * frozen,
        "visits_ge_3": (nh if upper else nl) >= 3,
        "push_aligned": push * side > 0,
        "body_half": h > l and (c - o) * side >= .5 * (h - l),
        "outer_quarter": h > l and (h-c if side == 1 else c-l) <= .25 * (h-l),
        "hour_aligned": (c - bars[0, 0]) * side > 0,
        "day_aligned": (c - today_open) * side > 0,
        "atr_rising": atr > frozen,
        "stop_near": abs(c - stop) <= frozen,
    }


def features(d, z):
    j = d.base[z.day] + z.minute // 15
    # Derive the stop from the two completed signal bars without using the fill.
    hist = d.a[j-4:j]
    if z.source == "breakout":
        anchor = min(z.high, hist[-2, 2]) if z.side == 1 else max(z.low, hist[-2, 1])
    else:
        # Upper break either closes back inside immediately or after an outside close.
        anchor = hist[-2:, 1].max() if hist[-2, 3] > z.high else hist[-1, 1]
    stop = anchor - z.side * .5 * z.atr
    np.testing.assert_allclose(stop, z.price - z.side * z.risk, atol=1e-7, rtol=0)
    return conditions(hist, d.atr[j-1], d.spot[z.day, 0, 0], z.source, z.side, z.minute,
                      z.low, z.high, z.atr, z.nl, z.nh, z.push, stop)


def metrics(t, values):
    q = t.assign(r=values, gross=values*t.risk)
    s = stats(q)
    return {k: s[k] for k in ("n", "w", "l", "flat", "win", "total", "dd", "sw", "sl", "pf")}


def periods(t):
    return {"full": t.index, "development": t.index[t.date < "2025"],
            "later": t.index[t.date >= "2025"], "walk": t.index[t.date >= "2022"],
            **{str(y): t.index[t.date.str.startswith(str(y))] for y in range(2019, 2027)}}


def fit(t, flags):
    changed = (t.R6 - t.R3).abs() > 1e-7
    rows = [("fixed3", t.R3.sum(), True), ("fixed6", t.R6.sum(), True)]
    for col in flags:
        flag = flags[col]
        eligible = all(b.sum() >= 20 and (b & changed).sum() >= 4 for b in (flag, ~flag))
        for k, use6 in [(6, flag), (3, ~flag)]:
            rows.append((f"{col}_yes{k}", t.R6.where(use6, t.R3).sum(), eligible))
    return max((r for r in rows if r[2]), key=lambda r: r[1])[0], rows


def targets(rule, flags):
    if rule.startswith("fixed"):
        return pd.Series(int(rule[-1]), index=flags.index)
    if rule == "exploratory":
        return pd.Series(np.where(flags.confirmed | flags.push_aligned, 6, 3), index=flags.index)
    name, yes = rule.rsplit("_yes", 1)
    return pd.Series(np.where(flags[name], int(yes), 9-int(yes)), index=flags.index)


def returns(t, choices):
    return t.R6.where(choices == 6, t.R3).where(choices != 2, t.R2)


def target_study(d, t):
    flags = pd.DataFrame([features(d, z) for z in t.itertuples()], dtype=bool)
    for k in (2, 3, 6):
        t[f"R{k}"] = [replay(d.spot[z.day], z, target=k) for z in t.itertuples()]
    orig = pd.read_csv("reports/004/trades.tsv", sep="\t")
    assert t.date.equals(orig.date) and t.date.is_unique
    np.testing.assert_allclose(t.R6, t.r, atol=1e-7)
    np.testing.assert_allclose(t.R6, orig.original_R, atol=.0000051, rtol=0)
    np.testing.assert_allclose(t.R2.where(t.side == 1, t.R3), orig.revised_R, atol=.0000051, rtol=0)
    log = pd.concat([t[["date", "source", "side", "minute", "R2", "R3", "R6"]], flags.astype(int)], axis=1)
    summary, rankings, splits, decisions, uncertainty, calendar = [], [], [], [], [], []
    groups = {"all": t, "short": t[t.side == -1], "confirmed": t[t.source == "breakout"],
              "up": t[t.side == 1], "down": t[(t.source == "breakout") & (t.side == -1)],
              "failed": t[t.source == "failed"]}
    for group, sub in groups.items():
        for period, ix in periods(sub).items():
            if period not in ("development", "later", "full"):
                continue
            for col in ["any", *flags]:
                for branch in ([1] if col == "any" else [1, 0]):
                    q = t.loc[ix] if col == "any" else t.loc[ix[flags.loc[ix, col] == branch]]
                    delta = q.R6 - q.R3
                    row = dict(group=group, period=period, question=col, yes=branch, n=len(q),
                               changed=(delta.abs() > 1e-7).sum(), gain6=delta.sum())
                    for k in (3, 6):
                        m = metrics(q, q[f"R{k}"])
                        row.update({f"{a}{k}": m[a] for a in ("total", "win", "dd")})
                    splits.append(row)
    for mode in ("short", "all"):
        sub = groups[mode]
        active = t.index.isin(sub.index)
        def choose(rule):
            return targets(rule, flags).where(active, 2)
        train = sub[sub.date < "2025"]
        winner, ranks = fit(train, flags.loc[train.index])
        for rule, score, allowed in ranks:
            rankings.append(dict(mode=mode, rule=rule, eligible=allowed, training_R=score, selected=rule == winner))
        plans = {rule: choose(rule) for rule, _, _ in ranks}
        # Added after reviewing the splits. Never a candidate in fit().
        plans["exploratory"] = choose("exploratory")
        plans["selected"] = choose(winner)
        wf = pd.Series(index=t.index, dtype=float)
        for y in range(2022, 2027):
            prior = sub[sub.date < str(y)]
            rule, _ = fit(prior, flags.loc[prior.index])
            ix = t.index[t.date.str.startswith(str(y))]
            wf.loc[ix] = choose(rule).loc[ix]
            decisions.append(dict(mode=mode, year=y, trained_through=y-1, training_n=len(prior), rule=rule))
        plans["annual"] = wf
        for name, choice in plans.items():
            r = returns(t, choice).where(choice.notna())
            if name in ("selected", "annual", "exploratory", "confirmed_yes6", "push_aligned_yes6"):
                log[mode+"_"+name+"_target"] = choice.astype("Int64")
                log[mode+"_"+name+"_R"] = r
            for period, ix in periods(t).items():
                if r.loc[ix].isna().any():
                    continue
                summary.append(dict(mode=mode, rule=name, period=period, **metrics(t.loc[ix], r.loc[ix])))
            if name not in ("selected", "annual", "fixed3", "fixed6", "exploratory",
                            "confirmed_yes6", "push_aligned_yes6"):
                continue
            for key in pd.period_range("2019-01", "2026-12", freq="M").astype(str):
                if name == "annual" and key < "2022":
                    continue
                ix = t.index[t.date.str.startswith(key)]
                calendar.append(dict(mode=mode, rule=name, month=key, **metrics(t.loc[ix], r.loc[ix])))
            if name not in ("annual", "selected", "exploratory", "confirmed_yes6", "push_aligned_yes6"):
                continue
            for start in (["2022"] if name == "annual" else ["2019", "2025"]):
                for const in ("fixed3", "fixed6"):
                    q = t.assign(r=r-returns(t, plans[const]))
                    m = months(q[q.date >= start], start, "2026")
                    low, high = interval(m)
                    uncertainty.append(dict(mode=mode, rule=name, start=start, vs=const, diff=m.sum(), low=low, high=high))
    for name, rows in [("entries", log), ("comparison", summary), ("training", rankings),
                       ("conditions", splits), ("annual_choices", decisions), ("paired", uncertainty),
                       ("months", calendar)]:
        write(rows, OUT / (name+".tsv"))


def eligible_reversion(z):
    mid = (z.high + z.low) / 2
    return z.low < z.price < z.high and (mid - z.price) * z.side > 0


def reversion(d, both):
    t = both.loc[[eligible_reversion(z) for z in both.itertuples()]].copy()
    assert t.date.is_unique and t.date.is_monotonic_increasing
    log = t[["date", "minute", "side"]].copy()
    rows = []
    for name, level in [("mid", (t.high+t.low)/2), ("edge", t.high.where(t.side == 1, t.low))]:
        target = (level-t.price)*t.side/t.risk
        values = pd.Series([replay(d.spot[z.day], z, target=target[z.Index]) for z in t.itertuples()], index=t.index)
        # Cross-check against raw level comparisons, including exact touches.
        exact, hit = [], []
        for z in t.itertuples():
            stop = z.price-z.side*z.risk
            s = z.side
            f = d.spot[z.day]
            outcome, reached = (f[365, 0]-z.price)*s/z.risk, False
            for o, h, l, _ in f[z.minute:365]:
                if (o-level[z.Index])*s >= 0:
                    outcome, reached = target[z.Index], True
                    break
                if (l <= stop if s == 1 else h >= stop):
                    outcome = min(-1., (o-z.price)*s/z.risk)
                    break
                if (h >= level[z.Index] if s == 1 else l <= level[z.Index]):
                    outcome, reached = target[z.Index], True
                    break
            hit.append(reached)
            exact.append(outcome)
        np.testing.assert_allclose(values, exact, atol=1e-7)
        log[name+"_target"] = target
        log[name+"_R"] = values
        log[name+"_hit"] = hit
        for side, sub in [("both", t), ("long", t[t.side == 1]), ("short", t[t.side == -1])]:
            for period, ix in periods(sub).items():
                rows.append(dict(exit=name, side=side, period=period, hits=log.loc[ix, name+"_hit"].sum(),
                                 **metrics(t.loc[ix], values.loc[ix])))
    write(log, MR / "entries.tsv")
    write(rows, MR / "comparison.tsv")
    print("Failed breaks before and after entry location filter", len(both), len(t))


def run(directory):
    d = load(directory, True, all_years=True)
    assert d.audit["sha256"] == json.loads(Path("reports/003/validation-input.json").read_text())["sha256"]
    assert len(d.dates) == 1969
    pair, both = signals(d)
    target_study(d, pair)
    reversion(d, both)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    run(parser.parse_args().directory)
