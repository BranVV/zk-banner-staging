"""Word & PowerPoint RS - набор на сръбското издание по образа на BG (InDesign).
Употреба: python3 build.py ШРИФТ МЕЖДУРЕДИЕ [SUF] -> out/body_<SUF>.html/.pdf (стр. 1..159)
Вход: blocks_bg.json (структура от BG PDF), tm_rs.json (превод), img2/ (картинки, сиви)."""
import json, re, sys, os, html
from weasyprint import HTML

FONT = float(sys.argv[1]) if len(sys.argv) > 1 else 10.6
LEAD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.38
SUF = sys.argv[3] if len(sys.argv) > 3 else 'a'
os.makedirs('out', exist_ok=True)
B = json.load(open('blocks_bg.json', encoding='utf-8'))
TM = json.load(open('tm_rs.json', encoding='utf-8'))
TYPE_FIX = {2365: 'sec'}
FORCE_BRK = {2086}                 # иначе 3 самотни реда в края на глава 11            # в BG е грешно набрано като глава

ICON = {
 '☑': '<svg viewBox="0 0 16 16" class="ic"><rect x="1.5" y="1.5" width="13" height="13" rx="2" fill="none" stroke="#000" stroke-width="1.6"/><path d="M4.2 8.3l2.6 2.6 5-5.6" fill="none" stroke="#000" stroke-width="1.8"/></svg>',
 '⛝': '<svg viewBox="0 0 16 16" class="ic"><rect x="1.5" y="1.5" width="13" height="13" rx="2" fill="none" stroke="#000" stroke-width="1.6"/><path d="M4.5 4.5l7 7M11.5 4.5l-7 7" stroke="#000" stroke-width="1.8"/></svg>',
 '⬅': '<svg viewBox="0 0 16 16" class="ic"><path d="M14 8H3M7 3.5L2.5 8 7 12.5" fill="none" stroke="#000" stroke-width="1.9"/></svg>',
 '➡': '<svg viewBox="0 0 16 16" class="ic"><path d="M2 8h11M9 3.5L13.5 8 9 12.5" fill="none" stroke="#000" stroke-width="1.9"/></svg>',
 '⬆': '<svg viewBox="0 0 16 16" class="ic"><path d="M8 14V3M3.5 7L8 2.5 12.5 7" fill="none" stroke="#000" stroke-width="1.9"/></svg>',
 '⬇': '<svg viewBox="0 0 16 16" class="ic"><path d="M8 2v11M3.5 9L8 13.5 12.5 9" fill="none" stroke="#000" stroke-width="1.9"/></svg>',
}
def inline(x):
    x = re.sub(r'<span class="emo">\s*(.)\s*</span>', lambda m: ICON.get(m.group(1), m.group(1)), x)
    x = x.replace('</b><b>', '').replace('<b></b>', '')
    x = x.replace('→', '<span class="ar">→</span>')
    return x.strip()

TITLE = 'WORD I POWERPOINT'
SUB = 'Praktični vodič za rad sa najčešće korišćenim kancelarijskim programima, po sistemu C.L.E.A.R.'
out = []; toc = []; lst = None; n_id = 0; prev_t = None
def close():
    global lst
    if lst is not None: out.append('<ul>' + ''.join(lst) + '</ul>'); lst = None
first_part = True
for i, b in enumerate(B):
    t = TYPE_FIX.get(i, b['t'])
    if t == 'img':
        close()
        f = f"img2/p{b['page']:03d}_{b['xref']}.png"
        w = b['w']
        cls = 'img big' if b['page'] == 8 else 'img'
        out.append(f'<div class="{cls}"><img src="{f}" style="width:{w:.1f}pt"></div>')
        prev_t = t; continue
    x = TM.get(str(i), None)
    if x is None or x == '': continue
    pieces = x.split('@@p@@')
    x = inline(pieces[0])
    if t == 'bul':
        if lst is None: lst = []
        lst.append(f'<li>{x}</li>')
    else:
        close()
        n_id += 1; aid = f'a{n_id}'
        if t == 'part':
            brk = '' if first_part else ' brk'
            first_part = False
            out.append(f'<div class="h1{brk}" id="{aid}">{x}</div>')
            toc.append(('part', x, aid))
        elif t == 'chap':
            brk = '' if prev_t == 'part' else ' brk'
            out.append(f'<div class="h2{brk}" id="{aid}">{x}</div>')
            toc.append(('chap', x, aid))
        elif t == 'sec':
            out.append(f'<div class="sec{" brk" if i in FORCE_BRK else ""}" id="{aid}">{x}</div>')
            if len(toc) < 4: toc.append(('isec', x, aid))   # само секциите на увода, като в BG
        elif t == 'bh' and re.fullmatch(r'<b>[\w.\-]+\.docx</b>', x):
            out.append(f'<p class="q">{x}</p>')      # пример за име на файл, не заглавие
        elif t == 'bh' and re.match(r'<b>[^<]*</b><br>(?!<b>)', x):
            hd, rest = x.split('<br>', 1)                # „ЗАГЛАВИЕ<br>обикновен текст“ -> заглавие + абзац
            out.append(f'<div class="h4">{hd}</div><p>{rest}</p>')
        elif t == 'bh':
            out.append(f'<div class="h4">{x}</div>')
        elif t == 'num':
            out.append(f'<p class="num">{x}</p>')
        else:
            cls = ''
            plain = re.sub(r'<[^>]+>', '', x)
            if re.fullmatch(r'„[^“]+“', plain.strip()): cls = ' class="q"'
            out.append(f'<p{cls}>{x}</p>')
    for extra in pieces[1:]:
        close(); out.append(f'<p>{inline(extra)}</p>')
    prev_t = t
close()

def tline(kind, txt, aid):
    plain = re.sub(r'<[^>]+>', '', txt)
    if kind == 'chap':
        plain = plain[0] + plain[1:].lower() if False else plain
    return f'<div class="t {kind}"><a href="#{aid}"><span class="tt">{html.escape(plain)}</span></a></div>'
def tc(s):   # „POGLAVLJE 1. WORD I POWERPOINT BEZ STRAHA“ -> „Poglavlje 1. Word i PowerPoint bez straha“
    keep = {'WORD': 'Word', 'POWERPOINT': 'PowerPoint', 'C.L.E.A.R.': 'C.L.E.A.R.'}
    ws = s.split(' '); r = []
    for k, w in enumerate(ws):
        core = w.rstrip(',:-'); core = core if core in keep else core.rstrip('.')
        if core in keep: r.append(w.replace(core, keep[core]))
        elif k == 0 or (k > 0 and ws[k-1].endswith('.') and re.match(r'\d+\.$', ws[k-1])) : r.append(w.capitalize())
        else: r.append(w.lower())
    return ' '.join(r)
T = []
for kind, txt, aid in toc:
    plain = re.sub(r'<[^>]+>', '', txt)
    if kind == 'part':
        if plain.startswith('DEO'): T.append('<div class="tgap"></div>')
        T.append(f'<div class="t part"><a href="#{aid}">{html.escape(plain)}</a></div>')
    elif kind == 'chap':
        T.append(f'<div class="t chap"><a href="#{aid}">{html.escape(tc(plain))}</a></div>')
    else:
        T.append(f'<div class="t isec"><a href="#{aid}">{html.escape(tc(plain))}</a></div>')
    if kind == 'part' and plain == 'ZAKLJUČAK': T.insert(len(T)-1, '<div class="tgap"></div>')

front = f'''
<section class="title"><div class="t1">WORD I<br>POWERPOINT</div><div class="t2">ZA POČETNIKE</div>
<div class="t3">{SUB}</div><div class="city">Sofija 2026</div></section>
<section class="imp">
<p class="tm">Robne marke, veb-sajtovi, nazivi proizvoda i usluga, kao i svaka druga intelektualna svojina koja se nalazi na slikama korišćenim u ovoj knjizi, pripadaju odgovarajućim kompanijama i zaštićeni su međunarodnim autorskim pravom. Slike koje sadrže robne marke, veb-sajtove, nazive proizvoda i usluga ili bilo koju drugu intelektualnu svojinu korišćene su da bi se dali konkretni primeri iz prakse ili postigla dodatna jasnoća u objašnjenjima. One se ne smeju tumačiti kao preporuka knjige ili odobrenje od strane odgovarajuće kompanije.</p>
<div class="ib"><div class="it">WORD I POWERPOINT ZA POČETNIKE</div>
<div class="is">PRAKTIČNI VODIČ ZA RAD SA NAJČEŠĆE KORIŠĆENIM KANCELARIJSKIM PROGRAMIMA, PO SISTEMU C.L.E.A.R.</div>
<div class="ie">PRVO IZDANJE</div>
<div class="ic2">Izdavačka kuća Zlatni Ključ<br>Sofija 2026</div>
<div class="cr">Sva prava zadržana © Izdavačka kuća Zlatni Ključ, 2026<br>Molimo te da ne umnožavaš, ne kopiraš i ne distribuiraš sadržaj ove knjige ni na koji način bez izričite saglasnosti izdavača! Hvala!</div></div>
</section>
<section class="toc"><div class="th">SADRŽAJ</div>{''.join(T)}</section>
'''

css = f'''
@page {{ size: 148mm 210mm; bleed: 5mm; margin: 14mm 14mm 19mm 20mm;
  @bottom-right {{ content: counter(page); font: 400 9.5pt "Fira Sans"; vertical-align: top; padding-top: 4.2mm; }} }}
@page :left {{ margin-left: 14mm; margin-right: 20mm;
  @bottom-right {{ content: none; }}
  @bottom-left {{ content: counter(page); font: 400 9.5pt "Fira Sans"; vertical-align: top; padding-top: 4.2mm; }} }}
@page front {{ @bottom-right {{ content: none; }} @bottom-left {{ content: none; }} }}
section.title, section.imp, section.toc {{ page: front; }}
html {{ font-family: "Fira Sans"; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto;
  hyphenate-limit-chars: 6 3 3; }}
body {{ margin: 0; }}
p {{ margin: 0 0 {FONT*0.42:.2f}pt 0; text-indent: 5mm; text-align: justify; orphans: 2; widows: 2; }}
p.num {{ text-align: left; }}
p.q {{ text-align: left; }}
b {{ font-weight: 700; }}
.ic {{ width: 0.95em; height: 0.95em; vertical-align: -0.13em; margin: 0 .15em; }}
.ar {{ font-family: "Fira Sans"; }}
ul {{ margin: 0 0 {FONT*0.42:.2f}pt 0; padding: 0; list-style: none; }}
li {{ position: relative; margin: 0 0 {FONT*0.18:.2f}pt 0; padding-left: 9.5mm; text-align: left; orphans: 2; widows: 2; }}
li::before {{ content: "•"; position: absolute; left: 5mm; }}
.h1, .h2, .sec, .h4 {{ hyphens: none; break-after: avoid; text-transform: uppercase; }}
.h1 {{ font: 800 15.5pt/1.2 "Fira Sans"; text-align: center; margin: 0 0 9mm 0; }}
.h2 {{ font: 700 12.6pt/1.25 "Fira Sans"; text-align: center; margin: 0 4mm 5mm 4mm; }}
.h1 + .h2 {{ margin-top: 0; }}
.brk {{ break-before: page; }}
.sec {{ font: 300 12.3pt/1.25 "Fira Sans"; text-align: center; margin: {FONT*1.35:.1f}pt 3mm {FONT*0.75:.1f}pt 3mm; }}
.h4 {{ font-size: {FONT}pt; font-weight: 700; text-transform: none; margin: {FONT*0.25:.1f}pt 0 {FONT*0.42:.2f}pt 5mm; text-align: left; }}
.img {{ text-align: center; margin: {FONT*0.6:.1f}pt 0 {FONT*0.8:.1f}pt 0; break-inside: avoid; }}
.img img {{ max-width: 100%; }}
.img.big img {{ max-width: 100%; }}
/* front */
section.title {{ height: 177mm; position: relative; text-align: center; break-after: page; }}
.title .t1 {{ font: 800 40pt/1.05 "Fira Sans"; margin-top: 46mm; }}
.title .t2 {{ font: 700 21pt/1.2 "Fira Sans"; margin-top: 2mm; }}
.title .t3 {{ font: 400 10pt/1.35 "Fira Sans"; margin: 3mm 6mm 0 6mm; hyphens: none; }}
.title .city {{ position: absolute; bottom: 0; left: 0; right: 0; font: 400 9.5pt "Fira Sans"; }}
section.imp {{ height: 177mm; position: relative; break-after: page; font-size: 8.3pt; line-height: 1.38; }}
.imp .tm {{ text-indent: 0; text-align: justify; hyphens: auto; }}
.imp .ib {{ position: absolute; bottom: 0; left: 0; right: 0; }}
.imp .it {{ font-weight: 700; }} .imp .is {{ font-size: 7.6pt; margin-bottom: 4mm; }}
.imp .ie {{ margin-bottom: 4mm; }} .imp .ic2 {{ margin-bottom: 3mm; }}
section.toc {{ break-after: page; }}
.toc .th {{ font: 700 12.6pt "Fira Sans"; text-align: center; margin: 0 0 6mm 0; }}
.toc .t {{ font-size: 9.6pt; line-height: 1.3; margin: 0 0 1.4mm 0; hyphens: none; }}
.toc .t a {{ color: #000; text-decoration: none; }}
.toc .t a::after {{ content: leader('.') " " target-counter(attr(href), page); }}
.toc .t.part {{ font-weight: 700; margin-top: 1mm; }}
.toc .t.chap {{ padding-left: 0; }}
.toc .t.isec {{ padding-left: 0; }}
.toc .tgap {{ height: 3mm; }}
'''
doc = f'<!doctype html><html lang="sr-Latn"><head><meta charset="utf-8"><style>{css}</style></head><body>{front}{"".join(out)}</body></html>'
hp = f'out/body_{SUF}.html'
open(hp, 'w', encoding='utf-8').write(doc)
d = HTML(hp, base_url='.').render()
d.write_pdf(f'out/body_{SUF}.pdf')
print(f'{FONT} {LEAD} -> {len(d.pages)} стр.')
