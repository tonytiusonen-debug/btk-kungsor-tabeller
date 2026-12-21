import json,re,sys,os
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from html import escape
base=json.loads(Path('start.json').read_text())
urls={n:'https://ft11.stream/resultat?vy=serier&serie='+v for n,v in [('3','herr-div3-osv'),('5','distrikt-vastmanland-div5')]}
def check(rows,old):
    prev={r[1]:int(r[2]) for r in old}
    if len(rows)!=len(old) or set(prev)!={r[1] for r in rows}: raise ValueError('Fel lag')
    for i,(rank,name,m,v,o,f,a,b,p) in enumerate(rows,1):
        if int(rank)!=i or int(m)<prev[name] or int(m)!=int(v)+int(o)+int(f) or int(p)!=2*int(v)+int(o): raise ValueError(name)
        if not all(re.fullmatch(r'\d+–\d+',x) for x in (a,b) if x!="–"): raise ValueError('Fel kvot')
    if sum(int(r[3])-int(r[5]) for r in rows) or sum(int(r[4]) for r in rows)%2: raise ValueError('Ofullständig omgång')
head="""<!doctype html><html lang="sv"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BTK Kungsör • Serietabeller</title><style>
body{font:15px system-ui;color:#122844;margin:0 auto;max-width:780px}section{margin:12px 0 24px;border:1px solid #dfe6ee;border-radius:12px;overflow:hidden}header{background:#102e53;color:white;padding:16px}small{color:#ffdc65;font-weight:bold;letter-spacing:1px}h2{margin:5px 0 0;font-size:21px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:center;padding:9px 3px}th{background:#e8eef5;font-size:13px}td:nth-child(2),th:nth-child(2){text-align:left}td:last-child{font-weight:bold}tr:nth-child(even){background:#f5f8fc}tr.club{background:#ffe27b;font-weight:bold}footer{padding:12px;color:#465b74;font-size:13px}a{color:#195595}@media(max-width:540px){td:nth-child(7),td:nth-child(8),th:nth-child(7),th:nth-child(8){display:none}body{font-size:13px}}</style>"""
def block(n,rows,stamp,mini=False):
    title='Division 3 herrar · ÖSSV' if n=='3' else 'Division 5 · Västmanland'
    cols=[0,1,2,8] if mini else ([0,1,2,3,4,5,8] if rows[0][6]=="–" else ([0,1,2,3,4,5,6,8] if rows[0][7]=="–" else range(9)))
    labels='# Lag Sp V O F Matcher Set P'.split()
    out=f'<section><header><small>BTK KUNGSÖR　 /　 2026–27</small><h2>{title}</h2></header><table><thead><tr>'+''.join(f'<th>{labels[j]}</th>' for j in cols)+'</tr></thead><tbody>'
    for row in rows:
        out+=('<tr class="club">' if row[1]=='BTK Kungsör' else '<tr>')+''.join('<td>'+escape(row[j])+'</td>' for j in cols)+'</tr>'
    return out+f'</tbody></table><footer>{stamp} · <a target="_blank" rel="noopener" href="{escape(urls[n])}">Se serien hos FT11</a></footer></section>'
def build(data):
    allblocks=''
    for n,(rows,stamp) in data.items():
        content=block(n,rows,stamp)
        Path(f'docs/div{n}.html').write_text(head+content)
        allblocks+=content
    Path('docs/start.html').write_text(head+block('3',*data['3'],mini=True))
    Path('docs/index.html').write_text(head+allblocks)
    Path('docs/data.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))

import time, urllib.request
from html import unescape

def name(x):
    s=unescape(re.sub('<[^>]*>','',x)).strip().replace(': ',' ')
    return 'BTK Kungsör' if s=='Kungsör' else s

def read(s):
    rows=[]
    table=s.split('<table class="series-table">',1)[1].split('</table>',1)[0]
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',table,re.S):
        cells=[name(c) for c in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        if not cells: continue
        rank,team,m,v,f,p=cells
        o=int(m)-int(v)-int(f)
        if o<0 or not all(x.isdecimal() for x in (rank,m,v,f,p)): raise ValueError('Ogiltig rad')
        rows.append([rank,team,m,v,str(o),f,'–','–',p])
    scores={r[1]:[0,0,0,0,0] for r in rows}
    for match in s.split('<div class="series-result"')[1:]:
        a,b=[name(x) for x in re.findall(r'<a [^>]*>(.*?)</a>',match,re.S)[:2]]
        x,y=map(int,re.fullmatch(r'(\d+)\s*-\s*(\d+)',name(match.split('class="match-score">',1)[1].split('</div>')[0])).groups())
        for team,u,w in [(a,x,y),(b,y,x)]:
            v=scores[team]
            v[0]+=u
            v[1]+=w
            v[2 if u>w else 3 if u==w else 4]+=1
    for r in rows:
        a,b,*record=scores[r[1]]
        if record!=list(map(int,r[3:6])): raise ValueError('Ofullständiga resultat')
        r[6]=f'{a}–{b}'
    return rows

def update(data,n,s,now):
    rows=read(s)
    old=data[n][0]
    check(rows,[r[:2]+['0'] for r in old])
    previous={r[1]:int(r[2]) for r in old}
    if any(int(r[2])<previous[r[1]] for r in rows): return 'Källan ligger efter'
    if all(int(r[2])==previous[r[1]] for r in rows):
        if [r[:7]+r[8:] for r in rows]!=[r[:7]+r[8:] for r in old]: raise ValueError('Granska rättelse')
        return 'Oförändrad'
    data[n]=[rows,now.strftime('Uppdaterad %Y-%m-%d kl. %H.%M från Minpingis')]
    return 'Uppdaterad'

def run():
    now=datetime.now(ZoneInfo('Europe/Stockholm'))
    if now.date().isoformat()>'2027-06-30': return
    path=Path('docs/data.json')
    path.parent.mkdir(exist_ok=True)
    data=json.loads(path.read_text()) if path.exists() else {n:[r,'Klubbens tabell hämtad 21 december 2026'] for n,r in base.items()}
    errors=[]
    for n,id in [('3','5769'),('5','7764')]:
        if n=='5': time.sleep(6)
        try:
            with urllib.request.urlopen('https://minpingis.se/serie/'+id,timeout=45) as response:
                print(n,update(data,n,response.read().decode(),now))
        except Exception as e:
            print(n,type(e).__name__,str(e)[:90])
            errors.append(n)
    build(data)
    if errors: raise SystemExit('Kontrollera '+str(errors))
if __name__=='__main__': run()
