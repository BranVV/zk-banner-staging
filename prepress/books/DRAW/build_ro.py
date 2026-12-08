"""Просто нарисувай -> RO „Desenează cu ușurință!“: набор по образа на BG (InDesign, Apparat -> Fira Sans).
Употреба: python3 build.py ШРИФТ МЕЖДУРЕДИЕ [SUF] [NOTES]  -> out/body_<SUF>.html/.pdf (стр. 1..159; 160 бонус, 161 реклама, 162 последна)
Вход: blocks_bg.json, tm_ro.json, img/ (сиви картинки от BG), fit.json (смалени картинки).
NOTES = брой страници NOTIȚE накрая (0-2, като BG)."""
import json, re, sys, os, html
from weasyprint import HTML

FONT = float(sys.argv[1]) if len(sys.argv) > 1 else 11.3
LEAD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.42
SUF = sys.argv[3] if len(sys.argv) > 3 else 'a'
NOTES = int(sys.argv[4]) if len(sys.argv) > 4 else 0
FIT = json.load(open('fit_ro.json')) if os.path.exists('fit_ro.json') else {}
os.makedirs('out', exist_ok=True)
B = json.load(open('blocks_bg.json', encoding='utf-8'))
TM = json.load(open('tm_ro.json', encoding='utf-8'))
TYPE_FIX = {884: 'sec'}          # в BG стъпка 11 на Упражнение 24 е набрана като „ЧАСТ“ (Bold 14)
BRK = set(FIT.get('brk', []))    # секции, които започват на нова страница (без самотни редове)
IMGW = {int(k): v for k, v in FIT.get('imgw', {}).items()}   # смалени картинки (pt)

def inline(x):
    x = x.replace('</b><b>', '').replace('<b></b>', '').replace('</b> <b>', ' ')
    x = re.sub(r'(?<=[|/\\\-()~•]) (?=[|/\\\-()~•])', '\u00a0', x)   # редиците от знаци (- | / \\) не се чупят
    x = x.replace('→', '<span class="ar">→</span>')
    return x.strip()

TITLE1, TITLE2 = 'DESENEAZĂ', 'CU UȘURINȚĂ!'
SUB = 'GHID PRACTIC DE DESEN'
# без автор в книгата и на корицата - решено от Bran 04.12.2026

out = []; toc = []; lst = None; n_id = 0
def close():
    global lst
    if lst is not None: out.append('<ul>' + ''.join(lst) + '</ul>'); lst = None
for i, b in enumerate(B):
    t = TYPE_FIX.get(i, b['t'])
    if t == 'img':
        close()
        w = IMGW.get(i, b['w'])
        w = min(w, 176*72/25.4 * b['w']/b['h'], 119*72/25.4)   # без разкривяване: височина <= 176 мм, ширина <= текста
        out.append(f'<div class="img" id="i{i}"><img src="{b["f"]}" style="width:{w:.1f}pt"></div>')
        continue
    if t == 'dots':
        close(); out.append(f'<p class="dots" style="padding-left:{max(0, b.get("x0", 14)):.0f}pt">{b["x"]}</p>'); continue
    x = TM.get(str(i))
    if not x: continue
    x = inline(x)
    if t == 'bul':
        if lst is None: lst = []
        head, *rest = x.split('@@p@@')            # в BG грешно слепен абзац след точка (1798, 1997)
        lst.append(f'<li>{head}</li>')
        if rest: close(); out.extend(f'<p>{r}</p>' for r in rest)
        continue
    close(); n_id += 1; aid = f'a{n_id}'
    if t == 'part':
        out.append(f'<div class="part" id="{aid}"><div class="pt">{x}</div></div>')
        toc.append(('part', x, aid))
    elif t == 'ex':
        m = re.match(r'(EXERCIȚIUL \d+\.)\s*(.*)', x)
        lab, ttl = (m.group(1), m.group(2)) if m else ('', x)
        brk = ' brk' if i in BRK else ''
        out.append(f'<div class="ex{brk}" id="{aid}"><div class="el">{lab}</div><div class="et">{ttl}</div></div>')
        toc.append(('ex', (lab, ttl), aid))
    elif t == 'sub':
        cls = 'subf' if i == len(B) - 1 else 'sub'
        out.append(f'<div class="{cls}" id="{aid}">{x}</div>')
    elif t == 'sec':
        brk = ' brk' if i in BRK else ''
        out.append(f'<div class="sec{brk}" id="{aid}">{x}</div>')
    elif t == 'bh':
        out.append(f'<p class="bh">{x}</p>')
    elif t == 'num':
        out.append(f'<p class="num">{x}</p>')
    else:
        out.append(f'<p>{x}</p>')
close()

def sc(s):   # „SAMO POVUCI LINIJU“ -> „Samo povuci liniju“
    s = s.lower()
    return (s[0].upper() + s[1:]).replace('flow', 'FLOW')
T = []
for kind, txt, aid in toc:
    if kind == 'part':
        plain = re.sub(r'<[^>]+>', '', txt)
        m = re.match(r'(PARTEA (?:a )?[IV]+(?:-a)?) - (.*)', plain)
        if m: lab = f'<b>{m.group(1)}</b> - {html.escape(sc(m.group(2)))}'
        elif plain.startswith('BINE'): lab = '<b>BINE AI VENIT ÎN LUMEA DESENULUI</b>'
        else: lab = f'<b>{html.escape(plain)}</b>'
        T.append(f'<div class="t tp"><a href="#{aid}">{lab}</a></div>')
    else:
        lab, ttl = txt
        T.append(f'<div class="t tx"><a href="#{aid}"><b>{lab.capitalize()}</b> {html.escape(sc(re.sub(r"<[^>]+>", "", ttl)))}</a></div>')

notes = ''.join('<section class="notes"><div class="nh">NOTIȚE</div>' + '<div class="nl"></div>' * 24 + '</section>' for _ in range(NOTES))
front = f'''
<section class="title">
<div class="tb"><div class="t1">{TITLE1}</div><div class="t2">{TITLE2}</div><div class="t3">{SUB}</div></div>
<div class="city">Golden Key Publishing Ltd.<br>Sofia, 2026</div></section>
<section class="imp">
<p class="tm">Mărcile comerciale, site-urile web, denumirile produselor și serviciilor, precum și orice altă proprietate intelectuală inclusă în imaginile folosite în această carte aparțin companiilor respective și sunt protejate de legislația internațională privind drepturile de autor. Imaginile sunt folosite ca exemple concrete din practică sau pentru mai multă claritate în explicații și nu trebuie interpretate ca o recomandare sau o susținere a cărții din partea companiei respective.</p>
<div class="ib"><div class="it">DESENEAZĂ CU UȘURINȚĂ!</div>
<div class="is">GHID PRACTIC DE DESEN</div>
<div class="is">PRIMA EDIȚIE</div>
<div class="ic2">Golden Key Publishing Ltd.<br>Sofia, 2026</div>
<div class="cr">Toate drepturile rezervate © Golden Key Publishing Ltd., 2026<br>Te rugăm să nu reproduci, să nu copiezi și să nu distribui conținutul acestei cărți în niciun fel fără acordul expres al editurii! Mulțumim!</div></div>
</section>
<section class="toc"><div class="th">CUPRINS</div>{''.join(T)}</section>
'''
NUM = 'font: 400 10pt "Fira Sans"; vertical-align: top; padding-top: 4mm;'
css = f'''
@page {{ size: 148mm 210mm; bleed: 5mm; margin: 12mm 11.5mm 19mm 18mm;
  @bottom-right {{ content: counter(page); {NUM} }} }}
@page :left {{ margin-left: 11.5mm; margin-right: 18mm;
  @bottom-right {{ content: none; }}
  @bottom-left {{ content: counter(page); {NUM} }} }}
@page front {{ @bottom-right {{ content: none; }} @bottom-left {{ content: none; }} }}
section.title, section.imp {{ page: front; }}
html {{ font-family: "Fira Sans"; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto;
  hyphenate-limit-chars: 6 3 3; hyphenate-character: "-"; }}
body {{ margin: 0; }}
p {{ margin: 0 0 {FONT*0.45:.2f}pt 0; text-indent: 5mm; text-align: justify; orphans: 2; widows: 2; }}
p.num {{ text-indent: 0; padding-left: 5mm; text-align: left; margin-bottom: {FONT*0.2:.2f}pt; }}
p.bh {{ text-align: left; break-after: avoid; }}
p.dots {{ text-indent: 0; letter-spacing: .2em; margin-bottom: {FONT*0.2:.2f}pt; }}
b {{ font-weight: 700; }}
.ar {{ font-family: "Fira Sans"; }}
ul {{ margin: 0 0 {FONT*0.45:.2f}pt 0; padding: 0; list-style: none; }}
li {{ position: relative; margin: 0 0 {FONT*0.12:.2f}pt 0; padding-left: 9mm; text-align: left; orphans: 2; widows: 2; }}
li::before {{ content: "•"; position: absolute; left: 5mm; }}
.part, .ex, .sec, .sub {{ hyphens: none; break-after: avoid; }}
.part {{ break-before: page; padding-top: 52mm; text-align: center; margin-bottom: 8mm; }}
.part .pt {{ font: 800 17pt/1.22 "Fira Sans"; }}
.ex {{ border-top: .6pt solid #000; border-bottom: .6pt solid #000; text-align: center; padding: 4.5mm 2mm; margin: {FONT*1.6:.1f}pt 0 {FONT*1.5:.1f}pt 0;
  font: 800 13.4pt/1.2 "Fira Sans"; break-inside: avoid; }}
.part + p + .ex, .part + .ex {{ margin-top: {FONT*1.0:.1f}pt; }}
.sub {{ font: 700 13.2pt/1.25 "Fira Sans"; text-align: center; text-decoration: underline; text-decoration-thickness: .6pt; text-underline-offset: 3pt; margin: {FONT*1.4:.1f}pt 4mm {FONT*0.9:.1f}pt 4mm; }}
.subf {{ font: 800 13.4pt/1.25 "Fira Sans"; text-align: center; margin-top: {FONT*0.8:.1f}pt; }}
.sec {{ font: 300 13.2pt/1.22 "Fira Sans"; text-align: center; margin: {FONT*1.3:.1f}pt 3mm {FONT*0.8:.1f}pt 3mm; }}
.ex + .sec, .sub + .sec {{ margin-top: 0; }}
.brk {{ break-before: page; }}
.img {{ text-align: center; margin: {FONT*0.6:.1f}pt 0 {FONT*0.8:.1f}pt 0; break-inside: avoid; }}
.img img {{ height: auto; }}
section.title {{ text-align: center; break-after: page; height: 178mm; position: relative; }}
.title .au {{ position: absolute; top: 9mm; left: 0; right: 0; font: 300 16pt "Fira Sans"; letter-spacing: .02em; }}
.title .tb {{ position: absolute; top: 74mm; left: 0; right: 0; }}
.title .t1 {{ font: 300 40pt/1.0 "Fira Sans"; }}
.title .t2 {{ font: 800 37pt/1.05 "Fira Sans"; margin-top: 1mm; }}
.title .t3 {{ font: 300 14pt/1.3 "Fira Sans"; margin-top: 2.5mm; }}
.title .city {{ position: absolute; top: 162mm; line-height: 1.5; left: 0; right: 0; font: 400 10.5pt "Fira Sans"; }}
section.imp {{ height: 177mm; position: relative; break-after: page; font-size: 8.6pt; line-height: 1.4; }}
.imp .tm {{ text-indent: 0; text-align: justify; hyphens: auto; }}
.imp .ib {{ position: absolute; bottom: 0; left: 0; right: 0; font-size: 9.5pt; }}
.imp .it {{ font-weight: 700; }} .imp .is {{ margin-bottom: 1mm; }}
.imp .ic2 {{ margin: 4mm 0 4mm 0; }}
section.toc {{ break-after: page; }}
.toc .th {{ font: 800 17pt "Fira Sans"; text-align: center; margin: 2mm 0 8mm 0; }}
.toc .t {{ font-size: 9.6pt; line-height: 1.3; margin: 0 0 1.25mm 0; hyphens: none; }}
.toc .t a {{ color: #000; text-decoration: none; }}
.toc .t a::after {{ content: leader('.') " " target-counter(attr(href), page); }}
.toc .t.tp {{ margin-top: 3.2mm; }}
.toc .t.tx {{ padding-left: 4mm; }}
section.notes {{ break-before: page; }}
.notes .nh {{ font: 700 12pt "Fira Sans"; text-align: center; margin: 2mm 0 5mm 0; }}
.notes .nl {{ border-bottom: .5pt solid #888; height: 6.35mm; }}
'''
doc = f'<!doctype html><html lang="ro"><head><meta charset="utf-8"><style>{css}</style></head><body>{front}{"".join(out)}{notes}</body></html>'
hp = f'out/body_{SUF}.html'
open(hp, 'w', encoding='utf-8').write(doc)
d = HTML(hp, base_url='.').render()
d.write_pdf(f'out/body_{SUF}.pdf')
print(f'{FONT} {LEAD} notes={NOTES} -> {len(d.pages)} стр.')
