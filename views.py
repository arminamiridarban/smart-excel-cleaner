from html import escape

def view(headers,rows,dup,s,after,start):
    ink='#172c48'
    green='#00745f'
    muted='#516681'
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 660" width="1120" height="660" font-family="Arial, sans-serif">']
    def box(x,y,w,h,color,r=0):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
    def text(x,y,value,size=15,color=ink,bold=400):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{bold}">{escape(str(value))}</text>')
    box(0,0,1120,660,'#ffffff')
    text(18,44,'SMART EXCEL CLEANER     /     DATA PREVIEW',14,green,700)
    text(18,88,'Cleaned records' if after else 'Original records',32,ink,700)
    text(840,83,f"{s['total']:,} source rows    /    {s['retained']:,} retained",16,muted)
    labels=[('Duplicates removed','removed'),('Spaces trimmed · cells','trimmed'),('Dates formatted','dates'),('Empty cells retained','missing')]
    for j,(label,key) in enumerate(labels):
        x=18+274*j
        box(x,114,260,94,'#edf7f4' if j<3 else '#fff4df',12)
        text(x+17,143,label,15,muted)
        text(x+17,184,s[key],31,green if j<3 else '#a5580d',700)
    box(18,230,1082,44,ink,7)
    for j,h in enumerate(headers[:6]):
        text(32+j*180,258,h[:17],15,'white',700)
    for i,row in enumerate(rows[start:start+8]):
        y=276+i*42
        repeated=not after and dup[start+i]
        box(18,y,1082,41,'#ffe9e5' if repeated else ('#f2f6fa' if i%2 else '#fff'))
        for j,v in enumerate(row[:6]):
            x=32+j*180
            val=str(v)
            if val!=val.strip():
                val='·'*(len(val)-len(val.lstrip()))+val.strip()+'·'*(len(val)-len(val.rstrip()))
            if not val:box(x-5,y+6,82,28,'#ffefcc',6)
            text(x,y+26,(val[:15]+'…' if len(val)>16 else val) or 'Missing',15,'#974d03' if not val else ('#ab4438' if repeated else ink))
    text(18,644,'Amber marks missing values. Counts for trimming and dates include all source rows.' if after else 'Coral marks duplicate rows to remove. Dots show leading or trailing spaces.',14,muted)
    return ''.join(out)+'</svg>'
