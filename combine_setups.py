"""Study 008. Route from signal information first, then score the resulting orders."""
import argparse
from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np
import pandas as pd

from exits import replay
from lab import boxes, entries, load
from target_conditions import write
from validate import interval, months, stats

OUT = Path("reports/008")
MODES = ("breakout", "mid", "edge", "reversion", "primary", "combined_mid",
         "combined_edge", "long2", "strict", "prior6", "prior_dynamic", "add_floor")
PRIOR = ("prior6", "prior_dynamic", "add_floor")


@dataclass(frozen=True)
class Signal:
    day: int
    date: str
    minute: int
    family: str
    side: int
    price: float
    stop: float
    close: float
    low: float
    high: float
    push: float

    @property
    def risk(self):
        return self.side * (self.price - self.stop)

    @property
    def mid(self):
        return (self.high + self.low) / 2

    @property
    def edge(self):
        return self.high if self.side == 1 else self.low

    def in_half(self, p):
        return self.low < p < self.high and (self.mid - p) * self.side > 0

    def room(self, p, goal):
        return (goal - p) * self.side >= (p - self.stop) * self.side > 0


def candidates(d):
    wanted = {"rolling25": "failed", "rolling13": "breakout"}
    events = []
    for (mode, level, tol, push), group in boxes(d):
        if mode not in wanted or (level, tol, push) != ("wick", .2, 0):
            continue
        family = wanted.pop(mode)
        for box in group:
            e = entries(d, box, family, 15)
            if e is None:
                continue
            day = box.day
            s = Signal(day, d.dates[day], e.minute, family, e.side, e.price,
                       e.anchor - e.side * .5 * box.atr, d.spot[day, e.minute-1, 3],
                       box.low, box.high, box.push)
            if s.risk >= .25 * box.atr:
                events.append(s)
        if not wanted:
            break
    assert len({(z.date, z.family) for z in events}) == len(events)
    return sorted(events, key=lambda z: (z.date, z.minute, z.family))


def plan(s, mode):
    """Return target multiple, or a reason for rejecting this candidate."""
    if mode not in MODES:
        raise ValueError(mode)
    if s.family == "breakout":
        if mode in ("mid", "edge", "reversion"):
            return None, "excluded"
        return (2 if mode == "long2" and s.side == 1 else 6), "continuation"
    if mode == "breakout":
        return None, "excluded"
    if mode in PRIOR:
        if s.side == -1:
            return (6 if mode == "prior6" or s.push < 0 else 3), "prior_ceiling"
        if mode != "add_floor":
            return None, "excluded"
    midpoint = mode in ("mid", "combined_mid") or (mode not in ("edge", "combined_edge") and s.side == 1)
    goal = s.mid if midpoint else s.edge
    if mode == "strict" and not (s.in_half(s.close) and s.room(s.close, goal)):
        return None, "signal_filter"
    if not s.in_half(s.price):
        return None, "open_location"
    if mode == "strict" and not s.room(s.price, goal):
        return None, "open_room"
    return (goal - s.price) * s.side / s.risk, "midpoint" if midpoint else "opposite_edge"


def route(events, mode):
    # One event per setup per day. Process simultaneous orders as a single batch.
    from itertools import groupby
    locked = set()
    for (date, minute), batch in groupby(events, key=lambda s: (s.date, s.minute)):
        group = [(s, *plan(s, mode)) for s in batch]
        live = [s for s, target, _ in group if target is not None]
        why = "later"
        take = None
        if date not in locked and live:
            prior = mode in PRIOR and any(s.family == "failed" and s.side == -1 for s in live)
            if not prior and len({s.side for s in live}) > 1:
                why = "opposite_tie"
            else:
                preferred = "failed" if prior else "breakout"
                take = min(live, key=lambda s: s.family != preferred)
                why = "tie_priority"
            locked.add(date)
        for s, target, label in group:
            status = label if target is None else ("taken" if take is s else why)
            yield s, target, label, status


def clock(minute):
    h, m = divmod(555+minute, 60)
    return f"{h:02d}:{m:02d}"


def simulate(d, events, mode):
    decisions = list(route(events, mode))
    records = []
    for s, target, label, status in decisions:
        r = np.nan if target is None else replay(d.spot[s.day], s, target=target)
        records.append(dict(date=s.date, time_IST=clock(s.minute), minute=s.minute, family=s.family,
                            side=s.side, exit_plan=label, target_R=target, status=status,
                            candidate_R=r, risk=s.risk))
    log = pd.DataFrame(records)
    t = log[log.status == "taken"].copy()
    assert t.date.is_unique and t.date.is_monotonic_increasing
    t["r"] = t.candidate_R
    t["gross"] = t.r * t.risk
    return t, log


def check_reference(runs):
    for study, mode, col in [(6, "prior6", "R6"), (6, "prior_dynamic", "all_exploratory_R"),
                             (7, "mid", "mid_R"), (7, "edge", "edge_R")]:
        old = pd.read_csv(f"reports/00{study}/entries.tsv", sep="\t")
        t = runs[mode].reset_index(drop=True)
        for field in ("date", "minute", "side"):
            np.testing.assert_array_equal(t[field], old[field])
        np.testing.assert_allclose(t.r, old[col], atol=1e-7, rtol=0)


def summary(t):
    s = stats(t)
    return {**{k: s[k] for k in ("n", "w", "l", "flat", "win", "total", "dd", "sw", "sl", "avg", "pf", "stress")},
            "ex_top3": t.r.sum()-t.r.nlargest(3).sum(),
            "breakouts": (t.family == "breakout").sum(),
            "reversions": (t.family == "failed").sum()}


def run(directory):
    d = load(directory, True, all_years=True)
    assert d.audit["sha256"] == json.loads(Path("reports/003/validation-input.json").read_text())["sha256"]
    assert len(d.dates) == 1969
    events = candidates(d)
    runs, logs, measures, monthly, paired = {}, [], [], [], []
    windows = {"full": ("2019", "2026"), "early": ("2019", "2024"), "later": ("2025", "2026")}
    for mode in MODES:
        t, log = simulate(d, events, mode)
        runs[mode] = t
        logs.append(log.drop(columns="risk").assign(strategy=mode))
        for period, (lo, hi) in {**windows, **{str(y): (str(y), str(y)) for y in range(2019,2027)}}.items():
            part = t[t.date.str[:4].between(lo, hi)]
            measures.append(dict(strategy=mode, period=period, **summary(part)))
        for month in pd.period_range("2019-01", "2026-12", freq="M").astype(str):
            p = t[t.date.str.startswith(month)]
            monthly.append(dict(strategy=mode, month=month, **summary(p)))
    check_reference(runs)
    for mode, ref in [("primary","breakout"), ("primary","reversion"), ("primary","prior_dynamic"),
                      ("strict","primary"), ("add_floor","prior_dynamic")]:
        for period, (lo, hi) in windows.items():
            a, b = [months(t[t.date.str[:4].between(lo, hi)], lo, hi) for t in (runs[mode], runs[ref])]
            low, high = interval(a-b)
            paired.append(dict(strategy=mode, reference=ref, period=period,
                               change_R=(a-b).sum(), low=low, high=high))
    all_rows = pd.concat(logs, ignore_index=True)
    main = all_rows[all_rows.strategy == "primary"].copy()
    eligible = main[main.target_R.notna()]
    overlaps = eligible[eligible.date.duplicated(keep=False)]
    assert len(eligible) == len(runs["breakout"]) + len(runs["reversion"])
    assert set(eligible.date) == set(runs["primary"].date) | set(overlaps[overlaps.status == "opposite_tie"].date)
    write(all_rows, OUT / "decisions.tsv")
    write(all_rows[all_rows.status == "taken"], OUT / "trades.tsv")
    write(overlaps, OUT / "overlaps.tsv")
    write(measures, OUT / "comparison.tsv")
    write(monthly, OUT / "months.tsv")
    write(paired, OUT / "paired.tsv")
    print(pd.DataFrame(measures).query("period == 'full'").round(3).to_string(index=False))
    print("Primary decisions", main.status.value_counts().to_dict())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    run(parser.parse_args().directory)
