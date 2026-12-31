"""Render the two comparisons from summary files without private prices."""
from pathlib import Path

import pandas as pd


def draw(folder):
    monthly = pd.read_csv(folder/"months.tsv", sep="\t")
    summary = pd.read_csv(folder/"comparison.tsv", sep="\t")
    full = summary[summary.period == "full"].set_index("strategy")[["total", "stress"]]
    names = ["add_floor", "prior_dynamic", "primary"]
    labels = ["Previous + failed floors", "Previous strategy", "Main combined rule"]
    colors = ["#00695c", "#7348a2", "#ae510c"]
    g = ['<svg xmlns="http://www.w3.org/2000/svg" width="940" height="650" viewBox="0 0 940 650">',
         '<title>Nifty 50, monthly cumulative gross R and execution sensitivity</title>',
         '<rect width="940" height="650" fill="#ffffff"/>',
         '<g font-family="Arial, sans-serif" font-size="15" fill="#152941">']

    def text(x, y, value, size=15, color="#152941", anchor="start", weight=400):
        g.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{anchor}" fill="{color}">{value}</text>')

    def line(x, y, x2, y2, color="#dae0e7", width=1):
        g.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" stroke-width="{width}"/>')

    text(30, 36, "Nifty 50  /  Cumulative gross R at month end", 23, weight=700)
    text(30, 63, "2019–2026  ·  One simulated entry per day at most  ·  Fixed initial risk", color="#536477")
    for i, name in enumerate(names):
        x = 30 + i*301
        line(x, 94, x+26, 94, colors[i], 4)
        text(x+34, 99, f"{labels[i]}   {full.loc[name,'total']:+.2f}R", 15, colors[i])
    def y(r):
        return 366-1.96*r
    g.append('<rect x="695" y="121" width="210" height="265" fill="#f1f5f9"/>')
    for r in range(0,121,30):
        line(65, y(r), 905, y(r))
        text(56, y(r)+5, f"{r}R", 13, anchor="end")
    for year in range(8):
        x = 65 + 105*year
        text(x+52.5, 403, str(2019+year), 14, anchor="middle")
    for i in (2, 1, 0):
        data = monthly[monthly.strategy == names[i]].sort_values("month").total.cumsum()
        assert len(data) == 96 and abs(data.iloc[-1]-full.loc[names[i],"total"]) < .0001
        points = " ".join(f"{65+8.75*j:.2f},{y(v):.2f}" for j,v in enumerate([0,*data]))
        dash = 'stroke-dasharray="6 4"' if i == 1 else ""
        g.append(f'<polyline points="{points}" fill="none" stroke="{colors[i]}" stroke-width="2.5" {dash}/>')
    line(30, 424, 910, 424)
    text(30, 456, "Extra R from adding failed floors", 20, weight=700)
    text(30, 480, "Each row subtracts the same assumed number of index points per round trip from both strategies.", 15)
    change = full.loc["add_floor"] - full.loc["prior_dynamic"]
    slope = (change.total - change.stress)/2
    cross = change.total/slope
    for i,cost in enumerate([0,cross,2]):
        v = change.total-cost*slope
        h = 514+i*38
        a = 596 + v*61
        text(34,h+5,f"{cost:.2f} points" if i != 1 else f"About {cost:.2f} points",16)
        color = "#00695c" if v > 0 else "#ac3e34"
        if i != 1:
            line(596,h,a,h,color,16)
            text(a+10 if v>0 else a-10,h+5,f"{v:+.2f}R",16,color,"start" if v>0 else "end",700)
        else:
            text(606,h+5,"Break-even difference",15)
    line(596,498,596,606,"#536477")
    text(30,632,"Sensitivity check only. Option premiums and rupee charges are outside this index simulation.",14,"#536477")
    g.append("</g></svg>")
    (folder/"comparison.svg").write_text("\n".join(g)+"\n",encoding="utf-8")


if __name__ == "__main__":
    draw(Path(__file__).parent)
