"""Create diagrams of time-ordered examples. No embedded source data files."""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
from lab import OUT,LOCAL,load,MODES,FAMILIES
from validate import picks

INK='#183049'
MUTED='#52687a'
UP='#087960'
DN='#bc4432'
BLUE='#2054ab'


def clock(i):
    x=int(i)+555
    return f'{x//60:02}:{x%60:02}'


class Figure:
    def __init__(self,title,height):
        self.items=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 {height}" width="1100" height="{height}" font-family="Arial,sans-serif"><title>{title}</title>',
                    f'<rect width="1100" height="{height}" fill="#fdfdfc"/>']

    def text(self,x,y,s,c=INK,size=16,anchor='start',bold=False):
        self.items.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{c}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{s}</text>')

    def line(self,x,y,a,b,c,w=1,dash='none'):
        self.items.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{a:.2f}" y2="{b:.2f}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')

    def rect(self,x,y,w,h,c):
        self.items.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')

    def save(self,name):
        (OUT/name).write_text(chr(10).join(self.items+['</svg>']),encoding='utf-8')


def chart(data,t,name):
    cfg=picks()[t.source]
    n=MODES[cfg['mode']][0]
    end=int(t.end)
    day=int(t.day)
    start=data.base[day]+end-n
    bars=data.a[start:data.base[day]+25]
    low,high=t.low,t.high
    top,bottom=max(bars[:,1].max(),high),min(bars[:,2].min(),low)
    spacing=942/len(bars)
    x=lambda i:42+spacing*i
    y=lambda v:435-295*(v-bottom)/(top-bottom)
    title={'range':'Range bounce','breakout':'Confirmed breakout','failed':'Failed breakout'}[cfg['family']]
    f=Figure(title,566)
    f.text(35,42,f'{title}   /   {t.date}   /   {"Long" if t.side==1 else "Short"}',size=26,bold=True)
    f.text(1060,42,f'{t.r:+.2f}R',UP if t.r>0 else DN,26,'end',True)
    f.text(35,77,f'Nifty 50 spot    ·    {n} bars    ·    {cfg["level"]} boundaries    ·    frozen at {clock(end*15)} IST    ·    {t.nl} floor visits, {t.nh} ceiling visits',MUTED,17)
    f.rect(x(0),y(high),spacing*n,y(low)-y(high),'#e3effe')
    for v in [low,high]:
        f.line(x(0),y(v),x(n),y(v),BLUE,1.8)
        f.line(x(n),y(v),984,y(v),BLUE,1.3,'5 4')
        f.text(1064,y(v)+5,f'{v:,.2f}',BLUE,15,'end')
    f.line(x(n),121,x(n),454,BLUE,1.2,'4 5')
    f.text(x(n/2),114,'Box formation',BLUE,15,'middle',True)
    for i,(o,h,l,c) in enumerate(bars):
        color=UP if c>=o else DN
        f.line(x(i+.5),y(h),x(i+.5),y(l),color,1.5)
        f.rect(x(i+.2),y(max(o,c)),.6*spacing,max(1.6,abs(y(o)-y(c))),color)
    if n>end:
        f.line(x(n-end),123,x(n-end),455,'#7c8890',1,'3 3')
        f.text(x(n-end),480,'Open',MUTED,15,'middle')
    entry=n-end+t.minute/15
    exit_=n-end+t.exit/15
    f.line(x(entry),123,x(entry),451,'#6940a1',2,'4 4')
    f.line(x(exit_),123,x(exit_),451,INK,1.5,'2 4')
    f.text(x(entry),114,'Entry','#6940a1',15,'middle',True)
    f.text(x(exit_),480,'Exit',INK,15,'middle',True)
    f.line(35,497,1065,497,'#d6dfe6')
    f.text(35,534,f'Entry {clock(t.minute)} at {t.price:,.2f}    ·    Initial risk {t.risk:.2f} points    ·    Exit {clock(t.exit)} ({t.reason})    ·    Move {t.gross:+.2f} points',INK,17)
    f.save(name)


def equity():
    t=pd.read_csv(LOCAL/'pair_total.csv')
    f=Figure('Cumulative R and drawdown',500)
    f.text(37,42,'Nifty 50   /   Confirmed breakout + short failed breakout',size=25,bold=True)
    f.text(37,76,'Cumulative spot R by date    ·    One signal per day    ·    No costs or compounding',MUTED,17)
    x=lambda date:60+980*(pd.Timestamp(date)-pd.Timestamp('2019-01-01')).days/(pd.Timestamp('2027-01-01')-pd.Timestamp('2019-01-01')).days
    y=lambda v:349-1.85*v
    f.rect(x('2025-01-01'),97,1040-x('2025-01-01'),333,'#e8f1fd')
    f.text(x('2025-01-01')+10,116,'2025–2026 check',BLUE,15)
    for v in (0,25,50,75,100):
        f.line(60,y(v),1040,y(v),'#ccd7e0')
        f.text(48,y(v)+5,str(v),MUTED,14,'end')
    for year in range(2019,2027):
        f.text(x(f'{year}-07-01'),462,str(year),MUTED,15,'middle')
    a,b,e,peak=60,y(0),0,0
    for row in t.itertuples():
        e+=row.r
        peak=max(peak,e)
        c=x(row.date)
        f.line(a,b,c,b,UP,2.4)
        f.line(c,b,c,y(e),UP,2.4)
        f.rect(c-1,380,3,4*(peak-e),DN)
        a,b=c,y(e)
    f.text(1050,76,f'{e:+.2f}R',UP,18,'end',True)
    f.text(60,377,'Drawdown in R',MUTED,14)
    f.text(47,424,'−11',MUTED,14,'end')
    f.save('equity.svg')


def render(path):
    equity()
    d=load(path,False)
    for k in [*FAMILIES,'breakout_total']:
        t=pd.read_csv(LOCAL/(k+'.csv'))
        for label,mask in [('win',t.r>0),('loss',t.r<0)]:
            chart(d,t[mask].iloc[0],k+'-'+label+'.svg')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    render(p.parse_args().directory)
