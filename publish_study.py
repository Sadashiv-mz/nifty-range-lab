"""Build the research tables and portable report using derived results only."""
from lab import OUT,LOCAL,FAMILIES
from validate import stats,select,PERIODS,picks
from review_charts import clock
import numpy as np
import pandas as pd
from html import escape

NAMES={'pair_total':'6R pair','pair':'Stability pair','all':'All three','breakout_total':'Confirmed · 6R',
       'breakout':'Confirmed · 3R','failed':'Failed · short','range':'Range · aligned','range_total':'Range · opposite'}
DATA={name:pd.read_csv(LOCAL/(name+'.csv')) for name in NAMES}
MAIN=DATA['pair_total']
SUMMARY=pd.read_csv(LOCAL/'summary.csv')
GRID=pd.read_csv(LOCAL/'grid.csv')
NL=chr(10)


def mdtable(h,rows):
    return NL.join(['| '+' | '.join(map(str,r))+' |' for r in [h,['---']+['---:']*(len(h)-1),*rows]])


def save(name,items):
    (OUT/name).write_text((NL*2).join(items)+NL,encoding='utf-8')


def breakdown(name,df):
    days=pd.Series((LOCAL/(name+'-boxes.csv')).read_text().splitlines())
    for f in [4,7]:
        for key in (map(str,range(2019,2027)) if f==4 else pd.period_range('2019-01','2026-12',freq='M').astype(str)):
            d=df[df.date.str[:f]==key]
            s=stats(d)
            yield [key,int((days.str[:f]==key).sum()),s['n'],s['w'],s['l'],s['flat'],
                   f'{s["win"]:.1f}%' if len(d) else '—',f'{s["total"]:+.2f}',f'{s["points"]:+.2f}',
                   s['sw'],s['sl'],f'{s["dd"]:.2f}']


CAL=['Period','Box days','Trades','W','L','Flat','Win rate','R','Points','Win run','Loss run','DD (R)']


def calendars():
    lines=['# Monthly and annual results','Box days count candidate patterns before entry checks. Trades count simulated entries. '
           'Streaks and drawdown reset in each row. The full report calculates them across year boundaries as well. '
           'A quiet month counts toward average frequency. Each combined rule takes one entry at most per date.']
    result={}
    for name,df in DATA.items():
        a=list(breakdown(name,df))
        result[name]=a
        lines+=['## '+NAMES[name],mdtable(CAL,a[:8]),mdtable(CAL,a[8:])]
    save('calendar.md',lines)
    return result


def diagnostics():
    headings=['Rule','Box days','Trades','Wins','Losses','Win %','R','Points','Win run','Loss run','DD (R)','Payoff','PF']
    parts=['# Rule comparisons','All totals are in Nifty 50 index points or multiples of initial index risk. '
           'Payoff compares the mean positive R to the absolute mean negative R. Profit factor uses sums. '
           'Failed-break settings were identical for both selections, so they appear once.']
    h=['Rule','R','R after 2 pts','After 5 pts','1 min later','Ex best','Ex best 3','95% resampled R']
    for period in ['full','dev','test']:
        a=[]; b=[]
        for k,v in NAMES.items():
            s=SUMMARY[(SUMMARY.name==k)&(SUMMARY.period==period)].iloc[0]
            t=select(DATA[k],*PERIODS[period])
            a.append([v,s.boxes,s.n,s.w,s.l,f'{s.win:.1f}',f'{s.total:+.2f}',f'{s.points:+.2f}',s.sw,s.sl,
                      f'{s.dd:.2f}',f'{s.payoff:.2f}',f'{s.pf:.2f}'])
            b.append([v,f'{s.total:+.2f}',f'{s.stress:+.2f}',f'{(t.r-5/t.risk).sum():+.2f}',
                      f'{t.delayed.sum():+.2f}' if t.delayed.notna().all() else '—',
                      f'{s.total-t.r.max():+.2f}',f'{s.total-t.r.nlargest(3).sum():+.2f}',f'{s.lower:+.2f} to {s.upper:+.2f}'])
        parts+=['## '+'–'.join(PERIODS[period]),mdtable(headings,a),mdtable(h,b)]
    parts+=['The 2- and 5-point deductions are hypothetical round-trip stresses only. The one-minute test enters one minute later, '
            'keeps the original stop, recomputes the target and assigns zero to skipped entries. '
            'For the 95% interval, resample circular blocks of three months 10,000 times, including months without trades. '
            'Intervals describe dispersion for the selected rules and do not correct for testing many variants.',
            '## Time of day and direction','These are exploratory splits of the 6R pair. The noon cut uses IST.']
    rows=[]
    for label,mask in [('Before noon',MAIN.minute<165),('Noon onward',MAIN.minute>=165),('Long',MAIN.side==1),('Short',MAIN.side==-1),
                       ('Opening box',MAIN.end==0),('Intraday confirmation',MAIN.end>0),
                       ('Push under 1.5 ATR',MAIN.push.abs()<1.5),('Push 1.5 ATR or more',MAIN.push.abs()>=1.5),
                       ('Failed short only',MAIN.source=='failed_total'),('Confirmed only',MAIN.source=='breakout_total')]:
        t=MAIN[mask]
        row=[label]
        for period in ('dev','test','full'):
            z=select(t,*PERIODS[period])
            row.extend([len(z),sum(z.r>0),f'{z.r.sum():+.2f}'])
        rows.append(row)
    parts.append(mdtable(['Subset','Dev N','W','Dev R','Check N','W','Check R','All N','W','All R'],rows))
    save('diagnostics.md',parts)


def parameter_report():
    a=GRID[GRID.eligible]
    parts=['# Development comparisons','2019–2024 only. Every row counts configurations, not independent tests. '
           'Some configurations create identical trades. A dash indicates that no combination met the minimum sample size. '
           'The search varied several parameters simultaneously. A group maximum is not a causal estimate.',
           f'{len(GRID):,} configurations generated at least one entry. Of these {len(a):,} met the activity requirements and {sum(a.total>0):,} were positive.']
    for key in ['mode','level','tol','push','tf','stop','target','side']:
        rows=[]
        for val,q in GRID.groupby(key):
            for fam,g in q.groupby('family'):
                e=g[g.eligible]
                rows.append([val,fam,len(g),len(e),sum(e.total>0),
                             f'{e.total.median():+.2f}' if len(e) else '—',f'{e.total.max():+.2f}' if len(e) else '—'])
        parts.extend(['## '+key,mdtable(['Value','Setup','Active','Eligible','Positive','Median R','Best R'],rows)])
    parts+=['## Matched rules','Hold every other parameter fixed at the two 6R selections. These comparisons include low-activity variants. '
            'Each line is an independent replay. Do not sum the lines.']
    for k in ['failed','breakout_total']:
        p=picks()[k]
        rows=[]
        for key in ['mode','level','tol','push','tf','stop','target','side']:
            tests=GRID
            for z,v in p.items():
                if z!=key:
                    tests=tests[tests[z]==v]
            for r in tests.sort_values(key).itertuples():
                rows.append([key,getattr(r,key),r.boxes,r.n,r.wins,f'{r.total:+.2f}',f'{r.stress:+.2f}'])
        parts+=['### '+NAMES[k],mdtable(['Change','Value','Box days','N','Wins','R','2 pt R'],rows)]
    save('parameters.md',parts)
    GRID.sort_values(['eligible','score'],ascending=False).to_csv(OUT/'development-grid.tsv',index=False,sep=chr(9),float_format='%.5f')


def ledger():
    h=['Day','Setup','Side','Box fixed','Floor','Ceiling','Entry','Level','Stop','Target','Exit','Why','Pts','R']
    rows=[]
    for t in MAIN.itertuples():
        rows.append([t.date,'Failed' if t.source=='failed_total' else 'Confirmed','Long' if t.side==1 else 'Short',
                     clock(t.end*15),f'{t.low:.2f}',f'{t.high:.2f}',clock(t.minute),f'{t.price:.2f}',
                     f'{t.price-t.side*t.risk:.2f}',f'{t.price+t.side*6*t.risk:.2f}',clock(t.exit),
                     t.reason,f'{t.gross:+.2f}',f'{t.r:+.3f}'])
    save('ledger.md',['# 6R pair · Every entry','All times in IST. Displayed values are rounded. Simulation uses unrounded levels.',mdtable(h,rows)])
    return h,rows


def portable(cals,ledger_data):
    def table(h,rows,tint=-1):
        a=['<div class="wrap"><table><thead><tr>']
        a.extend('<th>'+escape(str(x))+'</th>' for x in h)
        a.append('</tr></thead><tbody>')
        for row in rows:
            a.append('<tr>')
            for j,v in enumerate(row):
                cls=''
                if j==tint:
                    cls='pos' if float(v)>0 else 'neg' if float(v)<0 else ''
                a.append(f'<td class="{cls}">'+escape(str(v))+'</td>')
            a.append('</tr>')
        return ''.join(a)+'</tbody></table></div>'
    def svg(n):
        return (OUT/(n+'.svg')).read_text(encoding='utf-8')
    html=['''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Nifty 50 · Range lab</title>
<style>body{margin:0;background:#f6f6f1;color:#19324a;font:16px/1.52 "Segoe UI",sans-serif}
main{max-width:1120px;margin:auto;padding:24px}h1,h2{font-weight:650;line-height:1.2}h1{font-size:clamp(26px,4vw,42px);margin:12px 0}
p{max-width:820px}small{font-weight:600;letter-spacing:1px;color:#17695d}section,details{background:#fff;border:1px solid #dce1df;border-radius:12px;padding:17px;margin:16px 0}
svg{width:100%;height:auto;display:block}table{border-collapse:collapse;width:100%;font-size:14px;white-space:nowrap;font-variant-numeric:tabular-nums}
td,th{padding:8px;text-align:right;border-bottom:1px solid #e2e7ea}th{background:#ecf1f3}td:first-child,th:first-child{text-align:left}
.wrap{overflow:auto}summary{font-size:18px;font-weight:600;cursor:pointer}details[open] summary{margin-bottom:14px}
.pos{color:#06705a}.neg{color:#ac3724}.pos,.neg{font-weight:650}a{color:#174c8b}li{margin:8px 0}
@media(max-width:600px){main{padding:10px}section,details{padding:10px}}@media print{details{break-before:page}svg{break-inside:avoid}}</style></head><body><main>
<small>NIFTY 50 &nbsp; / &nbsp; SPOT INDEX &nbsp; / &nbsp; 2019–2026</small><h1>Two setups, one entry per day</h1>
<p>The 6R pair produced <b>+108.76R over 241 trades</b>. The last two years contributed +10.57R from 72 trades. Removing those two years’ three best trades changes their result to −7.43R. These are simulated index moves, before costs.</p>''',svg('equity'),
          '<section><h2>Annual results · 6R pair</h2>',table(CAL,cals['pair_total'][:8],7),
          '<p>W and L count winning and losing entries. Streaks and drawdown (DD) reset for each year. Full-period maximum runs were six wins and six losses. A box can form without a signal.</p></section>',
          '<details open><summary>How the 6R pair works</summary><ol>',
          *['<li>'+escape(x)+'</li>' for x in RULES],
          '</ol></details><h2>Monthly counts and returns</h2><p>Expand a strategy for all 96 months. A zero in the trades column means no entry qualified.</p>']
    for k,a in cals.items():
        html+=['<details><summary>'+NAMES[k]+'</summary>',table(CAL,a[8:],7),'</details>']
    html+=['<details><summary>All 241 entries · 6R pair</summary>',table(*ledger_data,tint=13),'</details><h2>Chart review</h2>']
    for k in ['failed','breakout_total','breakout','range']:
        html+=['<details><summary>'+NAMES[k]+' · first win and loss</summary>',svg(k+'-win'),svg(k+'-loss'),'</details>']
    html+=['<p>One R is the initial entry-to-stop distance. The 6R target was reached only 11 times. Other trades ended at the stop or the timed exit. Options premiums and rupee outcomes are outside this index study.</p></main></body></html>']
    (OUT/'nifty-spot.html').write_text(NL.join(html),encoding='utf-8')


RULES=[
'Use completed 15-minute Nifty 50 candles. Starting at 09:15, evaluate 13 and 25 bars separately every 15 minutes through 14:30 IST. Include previous-session bars where needed. Take each length’s first valid box and freeze it for the day.',
'Draw the floor at the lowest wick and ceiling at the highest wick. Width must be 1.25 to 6 times ATR. ATR here is the simple mean of the last 14 completed true ranges, including gaps. The last close and activation open must be strictly inside. A gap outside at activation cancels that box.',
'Count a visit when a wick extreme is within 20% of the box width of its edge and a later candle closes at least 35% of the width away from that edge. That return completes the visit. Start a new visit on a subsequent candle. Require three completed visits to one edge and at least one to the other. No minimum push is required.',
'25 bars, short only. The first breach must be above the ceiling. Require a close back inside on that candle or the next one. Sell the next open. Stop half a frozen ATR above the highest high of the failed move.',
'13 bars, either direction. Wait for a close outside. Within the next three bars, price must come within 0.1 frozen ATR of the edge or cross it and close on the breakout side or at the edge. Cancel on a close back through the edge. The bar immediately after the retest must close beyond the original breakout close. Enter at the next open. Put the stop half a frozen ATR beyond the more adverse of the retest extreme and box edge.',
'Skip an initial breach candle that crosses both edges. Reject risk below 0.25 frozen ATR. Use the earliest eligible signal before 15:00 IST and prefer the failed break on a tie. Target six times the initial risk, or exit at 15:20 IST. Never hold overnight.']


if __name__=='__main__':
    c=calendars()
    diagnostics()
    parameter_report()
    portable(c,ledger())
    save('rules.md',['# 6R pair · exact index rules']+[str(i+1)+'. '+z for i,z in enumerate(RULES)])
