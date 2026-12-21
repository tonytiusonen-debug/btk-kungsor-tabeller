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
        if (a,b)!=("–","–") and not all(re.fullmatch(r'\d+–\d+',x) for x in (a,b)): raise ValueError('Fel kvot')
    if sum(int(r[3])-int(r[5]) for r in rows) or sum(int(r[4]) for r in rows)%2: raise ValueError('Ofullständig omgång')
head="""<!doctype html><html lang="sv"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BTK Kungsör • Serietabeller</title><style>
body{font:15px system-ui;color:#122844;margin:0 auto;max-width:780px}section{margin:12px 0 24px;border:1px solid #dfe6ee;border-radius:12px;overflow:hidden}header{background:#102e53;color:white;padding:16px}small{color:#ffdc65;font-weight:bold;letter-spacing:1px}h2{margin:5px 0 0;font-size:21px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{text-align:center;padding:9px 3px}th{background:#e8eef5;font-size:13px}td:nth-child(2),th:nth-child(2){text-align:left}td:last-child{font-weight:bold}tr:nth-child(even){background:#f5f8fc}tr.club{background:#ffe27b;font-weight:bold}footer{padding:12px;color:#465b74;font-size:13px}a{color:#195595}@media(max-width:540px){td:nth-child(7),td:nth-child(8),th:nth-child(7),th:nth-child(8){display:none}body{font-size:13px}}</style>"""
def block(n,rows,stamp,mini=False):
    title='Division 3 herrar · ÖSSV' if n=='3' else 'Division 5 · Västmanland'
    cols=[0,1,2,8] if mini else ([0,1,2,3,4,5,8] if rows[0][6]=="–" else range(9))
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

def extract(page,n):
    table=page.locator('table').filter(has_text='Kungsör').first
    table.wait_for(timeout=45000)
    table.locator('tbody tr td:first-child').filter(has_text=re.compile(r'^1$')).first.wait_for(timeout=60000)
    rows=[]
    for tr in table.locator('tr').all():
        cells=[' '.join(x.split()) for x in tr.locator('td,th').all_inner_texts()]
        if not cells or not cells[0].isdigit(): continue
        if len(cells)==10: cells.pop(6)
        name=tr.locator('button[aria-label^="Snabbvy för "]')
        if name.count()==1: cells[1]=name.get_attribute('aria-label').removeprefix('Snabbvy för ').strip()
        if len(cells)!=9: raise ValueError('Tabellens format ändrat')
        if cells[1]=='Kungsör': cells[1]='BTK Kungsör'
        for i in (6,7): cells[i]=re.sub(r'\s*[-–:]\s*','–',cells[i])
        rows.append(cells)
    return rows

def compare(rows,old):
    check(rows,old)
    for i in (6,7):
        if sum(int(r[i].split('–')[0])-int(r[i].split('–')[1]) for r in rows):
            raise ValueError('Obalans i match- eller setkvot')
    if rows==old: return False
    if sum(int(r[2]) for r in rows)==sum(int(r[2]) for r in old):
        raise ValueError('Rättelse utan nya matcher, behöver granskas')
    return True

def run():
    from playwright.sync_api import sync_playwright
    now=datetime.now(ZoneInfo('Europe/Stockholm'))
    if now.date().isoformat()>'2027-06-30':
        print('Säsongen avslutad')
        return
    Path("docs").mkdir(exist_ok=True)
    if not Path("docs/data.json").exists(): build({n:[rows,"Klubbens tabell hämtad 21 december 2026"] for n,rows in base.items()})
    data=json.loads(Path('docs/data.json').read_text())
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.getenv('CHROME_PATH') or None)
        for n,url in urls.items():
            page=browser.new_page(viewport={'width':1500,'height':1000})
            try:
                page.goto(url,wait_until='domcontentloaded',timeout=60000)
                rows=extract(page,n)
                if compare(rows,data[n][0]):
                    page.wait_for_timeout(3000)
                    if extract(page,n)!=rows: raise ValueError('Tabell under ändring')
                    data[n]=[rows,now.strftime('Uppdaterad %Y-%m-%d kl. %H.%M från FT11')]
                    print('Ny tabell',n)
                else: print('Oförändrad',n)
            except Exception as e:
                print('Behåller tidigare tabell',n,type(e).__name__)
                errors.append(n)
            finally: page.close()
        browser.close()
    build(data)
    if errors: raise SystemExit('Kontrollera division '+', '.join(errors))

if __name__=='__main__': run()
