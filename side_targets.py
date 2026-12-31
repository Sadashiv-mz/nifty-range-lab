"""Study 004. Replay study 003's fixed spot signals with different long and short exits."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from exits import replay
from lab import LOCAL, load
from validate import interval, months, stats


def run(directory):
    data = load(directory, True, all_years=True)
    spot = dict(zip(data.dates, data.spot))
    base = pd.read_csv(LOCAL / "pair_total.csv").sort_values("date")
    out = Path("reports/004")
    out.mkdir(parents=True, exist_ok=True)
    dev = base.date < "2025"
    long = base.side == 1
    targets = [*np.arange(1, 8.5, .5), 10, 12]
    cases = {}
    for target in targets + [np.inf]:
        t = base.copy()
        t["r"] = [replay(spot[z.date], z, target=2 if z.side == 1 else target)
                  for z in base.itertuples()]
        t["gross"] = t.r * t.risk
        cases[target] = t

    def ratio(q):
        s = stats(q)
        return s["total"] / s["dd"]

    def stability(q):
        annual = q.groupby(q.date.str[:4]).r.sum()
        return annual.mean() - annual.std(ddof=0)

    chosen = max(targets, key=lambda k: ratio(cases[k][dev]))
    stable = max(targets, key=lambda k: stability(cases[k][dev]))
    highest = max(targets, key=lambda k: cases[k][dev].r.sum())
    t = cases[chosen]
    lines = [
        "# 004 · Long target fixed at 2R",
        "",
        f"**{chosen:g}R shorts** gave the largest total R per unit of maximum drawdown in 2019–2024. "
        f"**{stable:g}R shorts** scored highest for annual consistency (average annual R minus one population standard deviation). "
        f"**{highest:g}R shorts** earned the most development R among fixed targets. "
        "The selection criteria are exploratory. The later years were previously studied.",
        "",
        "The [original entries](../003/ledger.md) use two [spot setups](../003/rules.md). "
        "All longs are confirmed breakouts. Shorts include both confirmed breakdowns and failed upside breaks. "
        "Keep the same initial stops and first entry per day, replay each minute through the 15:20 IST cutoff, "
        "and take the full exit at the first stop, target or cutoff. Gaps through stops fill at the open. "
        "Assume the stop first for ambiguous minutes. Results are gross index R, without compounding or option charges.",
        "",
        "## Short targets with every long fixed at 2R",
        "",
        "The two rightmost columns remove the three best trades within the later period and count short target hits over all years. "
        "All other results combine both directions. The final row keeps only the stop and timed exit on shorts.",
        "",
        "| Short target | 2019–24 R | Dev R / DD | 2025–26 R | Full R | Win % | Full DD (R) | Later R ex top 3 | Short hits |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for k,q in cases.items():
        s = stats(q)
        v = q[~dev].r
        label = f"{k:g}R" if np.isfinite(k) else "Uncapped"
        lines.append(f"| {label} | {q[dev].r.sum():+.2f} | {ratio(q[dev]):.2f} | {v.sum():+.2f} | "
                     f"{s['total']:+.2f} | {s['win']:.2f} | {s['dd']:.2f} | "
                     f"{v.sum()-v.nlargest(3).sum():+.2f} | {(q[~long].r == k).sum()} |")
    lines.extend(["", "## Direction and period comparison", "",
                  "| Sample | Trades | Wins | Losses | Total R | Points | Mean R | Payoff | PF | DD (R) | Win streak | Loss streak |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"])
    for label,q in [("Original 6R both",base),("Original longs",base[long]),
                    ("Original shorts",base[~long]),("New longs",t[long]),("New shorts",t[~long]),
                    ("New combined",t),("New 2019–24",t[dev]),("New 2025–26",t[~dev])]:
        s = stats(q)
        lines.append(f"| {label} | {s['n']} | {s['w']} | {s['l']} | {s['total']:+.2f} | {s['points']:+.2f} | "
                     f"{s['avg']:+.2f} | {s['payoff']:.2f} | {s['pf']:.2f} | {s['dd']:.2f} | {s['sw']} | {s['sl']} |")
    m = months(t,"2019","2026")
    m = m.mask(m.abs()<1e-8,0)
    inactive = len(m)-t.date.str[:7].nunique()
    a,b = interval(months(t[~dev],"2025","2026"))
    change = t.r-base.r
    lines.extend(["", "Payoff is the average win divided by the absolute average loss. PF compares total wins to absolute total losses. DD is the largest decline from a prior cumulative R peak.",
                  "", f"Across 96 months, {(m>0).sum()} were positive, {(m<0).sum()} negative and "
                  f"{(m==0).sum()-inactive} flat with entries and {inactive} inactive. The 2025–26 three-month block bootstrap interval for total R "
                  f"was {a:+.2f}R to {b:+.2f}R (95%, 10,000 draws). This interval does not adjust for parameter selection.",
                  "", f"Against the original 6R exits, {(change>1e-7).sum()} entries improved, {(change< -1e-7).sum()} earned less "
                  f"and {(change.abs()<=1e-7).sum()} were unchanged. The two-point stress produced {stats(t)['stress']:+.2f}R overall "
                  f"and {stats(t[~dev])['stress']:+.2f}R in the later period. This is a sensitivity check in index points.",
                  "", "## Annual and monthly results", "",
                  "| Period | Entries | Wins | Losses | Long R | Short R | Total R | 6R both |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|"])
    for key in [*map(str,range(2019,2027)),*m.index]:
        mask = t.date.str.startswith(key)
        x = t[mask]
        lines.append(f"| {key} | {len(x)} | {(x.r>0).sum()} | {(x.r<0).sum()} | "
                     f"{x.r[x.side==1].sum():+.2f} | {x.r[x.side==-1].sum():+.2f} | {x.r.sum():+.2f} | {base[mask].r.sum():+.2f} |")
    lines.extend(["", "## Reproduction", "",
                  "Run validate.py on the study 003 spot directory, then run side_targets.py with the same directory argument. "
                  "Both scripts use only nifty50_1m.csv. The [trade comparison](trades.tsv) shows the original and revised returns."])
    (out/"results.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    pd.DataFrame(dict(date=t.date,setup=t.source,side=np.where(long,"long","short"),
                      target_R=np.where(long,2,chosen),original_R=base.r,revised_R=t.r,
                      change_R=change,index_points=t.gross)).to_csv(out/"trades.tsv",sep="\t",index=False,float_format="%.5f")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    run(p.parse_args().directory)
