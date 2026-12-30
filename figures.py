"""Render a single trading session as a standalone, GitHub-readable chart."""


def clock(i):
    minutes = 555 + 15*i
    return f'{minutes//60:02}:{minutes%60:02}'


def chart(path, date, bars, box, outcome):
    ink, muted, blue = '#172d42', '#50657a', '#2156a1'
    chunks = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 575" width="1080" height="575" font-family="Segoe UI,Arial,sans-serif">',
              f'<title>Nifty 50, {date}. Range confirmed at {clock(box.end)} IST</title>',
              '<rect width="1080" height="575" fill="#fcfdfd"/>']
    add = chunks.append

    def label(x, y, s, color=ink, size=16, anchor="start", weight=400):
        add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')

    def line(x1,y1,x2,y2,color,width=1,dash="none"):
        add(f'<line x1="{x1}" y1="{y1:.1f}" x2="{x2}" y2="{y2:.1f}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def x(i):
        return 54+38*i

    low, high = min(b.l for b in bars), max(b.h for b in bars)

    def y(price):
        return 454 - 332*(price-low)/(high-low)

    label(36,39,f'Nifty 50   /   {date}   /   15 minutes',ink,24,weight=600)
    label(36,71,f'Range {box.floor:,.2f} – {box.ceiling:,.2f}     ·     Confirmed at {clock(box.end)} IST     ·     First breach outcome — {outcome}',muted)
    start, end = x(box.start)-19, x(box.end)-19
    top, bottom = y(box.ceiling), y(box.floor)
    add(f'<rect x="{start}" y="{top:.1f}" width="{end-start}" height="{bottom-top:.1f}" fill="#e6f0ff"/>')
    for price in (box.ceiling, box.floor):
        yy=y(price)
        line(start,yy,end,yy,blue,2)
        line(end,yy,990,yy,blue,1.6,"5 4")
        label(1061,yy+5,f'{price:,.2f}',blue,15,'end',600)
    line(start,(bottom+top)/2,end,(bottom+top)/2,'#8fa9c2',1,'3 4')
    line(end,113,end,472,'#8495ac',1.5,'4 4')
    label((start+end)/2,106,'Range formation',blue,15,'middle',600)
    label(start-76,106,'Push',muted,15,'middle')
    for i,b in enumerate(bars):
        color = '#067762' if b.c>=b.o else '#bf4934'
        line(x(i),y(b.l),x(i),y(b.h),color,1.7)
        add(f'<rect x="{x(i)-9}" y="{min(y(b.o),y(b.c)):.1f}" width="18" height="{max(abs(y(b.o)-y(b.c)),1.8):.1f}" fill="{color}"/>')
        if i%4 == 0:
            label(x(i),499,clock(i),muted,15,'middle')
    floor_side = len(box.lows) >= box.required
    for n,i in enumerate(box.lows if floor_side else box.highs,1):
        px=x(box.start+i)
        yy=bottom+39 if floor_side else top-32
        line(px,bottom+11 if floor_side else top-9,px,yy,blue)
        add(f'<circle cx="{px}" cy="{yy:.1f}" r="13" fill="{blue}"/>')
        label(px,yy+5,n,'#ffffff',15,'middle',600)
    line(32,519,1048,519,'#cedae5')
    label(36,551,'Numbered circles mark separate visits. Dashed edges show the frozen levels after confirmation.',muted)
    add('</svg>')
    path.write_text(chr(10).join(chunks),encoding='utf-8')
