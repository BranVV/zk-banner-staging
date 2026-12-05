"""Набор на сръбското издание на „Думите, които продават“ -> out/rs.html, out/rs_body.pdf
python3 build_rs.py FONT_PT LEAD [fit.json]"""
import json, re, html, sys, os
from weasyprint import HTML, CSS
D = '/home/claude/dumite'
FONT = float(sys.argv[1]) if len(sys.argv) > 1 else 12.6
LEAD = float(sys.argv[2]) if len(sys.argv) > 2 else 1.2
FIT = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else {}
B = json.load(open(f'{D}/out/bg.json'))
SEG = json.load(open(f'{D}/out/segs.json')); TM = json.load(open(f'{D}/tr/tm_rs.json'))
IDX = {s: i for i, s in enumerate(SEG)}
def tr(s):
    s = s.strip()
    if s not in IDX: raise KeyError(s[:80])
    return TM[str(IDX[s])]
def nob(s): return re.sub(r'</?b>', '', s).strip()

TITLE = 'Reči koje prodaju'
SUB = 'Tajne ubeđivanja za one koji žele da osvoje poverenje ljudi i pretvore ga u prihod'

# ---- TOC: кои заглавия влизат (огледало на BG съдържанието)
def toc_title(t, kind):
    """caps -> изречение за съдържанието"""
    s = t.lower()
    s = s[0].upper() + s[1:]
    s = re.sub(r'^(poglavlje \d+\. )(\w)', lambda m: m.group(1).capitalize() + m.group(2).upper(), s, flags=re.I)
    s = s.replace('Poglavlje', 'Poglavlje')
    s = re.sub(r't\.r\.u\.s\.t\.', 'T.R.U.S.T.', s, flags=re.I)
    for w in ('Target', 'Relate', 'Understand', 'Show', 'Transition'):
        s = re.sub(r'\b' + w.lower() + r'\b', w, s)
    s = re.sub(r'^([trust]) - ', lambda m: m.group(1).upper() + ' - ', s)
    s = s.replace('„ne“', '„Ne“')
    s = re.sub(r'^(nedelja \d+: )(\w)', lambda m: m.group(1).capitalize() + m.group(2).upper(), s, flags=re.I)
    s = re.sub(r'^nedelja', 'Nedelja', s)
    s = re.sub(r'^(\d+\.\d+ )(\w)', lambda m: m.group(1) + m.group(2).upper(), s)
    # след „ - “ в подзаглавията на глава 4 (T - Target: Pronađi...) главна буква след двоеточие
    s = re.sub(r'(: )(\w)', lambda m: m.group(1) + m.group(2).upper(), s) if re.match(r'^[TRUS] - ', s) else s
    return s

out = []; toc = []; chap = 0; nid = 0; in_ch4 = in_ch23 = in_intro = False
FULLIMG = {'i-001.png', 'i-002.png', 'i-010.png', 'i-017.png'}
def H(cls, text, tocentry=None, level=0, extra=''):
    global nid
    nid += 1; hid = f'h{nid}'
    if tocentry: toc.append((hid, level, tocentry))
    out.append(f'<div class="{cls}" id="{hid}"{extra}>{text}</div>')

for b in B:
    t = b['t']
    if t == 'img':
        f = b['h']
        if f in FULLIMG:
            out.append(f'<div class="fullimg"><img src="{D}/img_rs/{f}"></div>')
        elif f == 'i-019.png':
            out.append(f'<div class="fullimg tbl"><img src="{D}/img_rs/i-019r.png"></div>')
        else:
            st = FIT.get('figw', {}).get(f)
            out.append(f'<div class="fig"><img src="{D}/img_rs/{f}"' + (f' style="width:{st}%"' if st else '') + '></div>')
        continue
    if t == 'table':
        rows = json.loads(b['h'])
        trs = []
        for ri, r in enumerate(rows):
            cells = [tr(re.sub(r'\s+', ' ', (c or '').replace('-\n', '').replace('\n', ' '))) for c in r]
            tag = 'th' if (ri == 0 and b['pg'] == 146) else 'td'
            trs.append('<tr>' + ''.join(f'<{tag}>{c}</{tag}>' for c in cells) + '</tr>')
        if out and out[-1].startswith('<table class="mt">'):
            out[-1] = out[-1].replace('</table>', ''.join(trs) + '</table>')
        else:
            out.append('<table class="mt">' + ''.join(trs) + '</table>')
        continue
    s = tr(b['h'])
    if not s: continue
    if t == 'part':
        H('h1', nob(s), nob(s), 0); in_intro = False
    elif t == 'chapter':
        txt = nob(s)
        if txt in ('UVOD', 'ZAVRŠNA REČ'):
            in_intro = txt == 'UVOD'
            H('h2 solo', txt, txt, 0)
        else:
            chap += 1; in_ch4 = chap == 4; in_ch23 = chap == 23
            H('h2', txt, toc_title(txt, 'ch'), 1, f' data-ch="{chap}"')
    elif t == 'section':
        if '§§' in s: raise ValueError(s)
        txt = nob(s)
        H('h3', txt, toc_title(txt, 'sec') if (in_intro or in_ch4 or in_ch23) else None, 2)
    elif t == 'sub':
        txt = nob(s)
        H('h4', txt, toc_title(txt, 'sub') if (in_ch4 and re.match(r'^[TRUS] - ', txt)) else None, 2)
    elif t == 'callout':
        out.append(f'<div class="callout"><span>{nob(s)}</span></div>')
    elif t == 'li':
        out.append(f'<div class="li">{s}</div>')
    elif t == 'bp' and nob(s) == nob(s).upper() and len(nob(s)) < 90 and not nob(s).startswith('„') and re.search('[A-ZČĆŠŽĐ]{3}', nob(s)):
        txt = nob(s)
        H('h4 bh', txt, toc_title(txt, 'sub') if (in_ch4 and re.match(r'^[TRUS] - ', txt)) else None, 2)
    elif t in ('p', 'bp'):
        if '§§' in s:
            a, h = s.split('§§'); out.append(f'<p>{a}</p>'); H('h3', h); continue
        cls = ' class="bp"' if t == 'bp' else ''
        if re.match(r'^\d+\. ', nob(s)) and t == 'p': cls = ' class="num"'
        out.append(f'<p{cls}>{s}</p>')

body = '\n'.join(out)
# главите (и части) започват на нова страница; група h1+h2 заедно
body = body.replace('<div class="h1"', '<div class="pb"></div><div class="h1"')
body = re.sub(r'(?<!</div>)\n<div class="h2', '\n<div class="pb"></div><div class="h2', body)
body = re.sub(r'(<div class="h1"[^>]*>.*?</div>)\n<div class="pb"></div>', r'\1\n', body)
# цели страници със снимки: на своя страница
body = body.replace('<div class="pb"></div><div class="fullimg', '<div class="fullimg')

# fit: стегнати глави (по номер)
fitcss = ''
for ch, v in FIT.get('chap', {}).items():
    fitcss += f'.c{ch} p, .c{ch} .li {{ line-height: {LEAD + v:.4f}; }}\n'
# обвиване на главите в секции с клас
parts = re.split(r'(<div class="pb"></div>)', body)
body2 = []; cur_ch = 0
for seg in parts:
    m = re.search(r'data-ch="(\d+)"', seg)
    if m: cur_ch = int(m.group(1))
    if seg == '<div class="pb"></div>': body2.append(seg); continue
    body2.append(f'<section class="c{cur_ch}">{seg}</section>')
body = ''.join(body2)

from PIL import ImageFont
_TF = ImageFont.truetype(f'{D}/fonts/CormorantGaramond-Regular.ttf', 116)
def tw(x): return _TF.getlength(x) / 10 * 11.2 / 11.6
def tocwrap(txt, lvl, caps):
    avail = 323 - (14 if lvl == 2 else 0) - 34
    t2 = txt.upper() if caps else txt
    if tw(t2) <= avail: return html.escape(txt)
    words = txt.split(' '); best = None; bs = -1
    for k in range(1, len(words)):
        a = ' '.join(words[:k]); a2 = a.upper() if caps else a
        b = ' '.join(words[k:]); b2 = b.upper() if caps else b
        if tw(a2) <= avail + 30 and tw(b2) <= avail:
            sc = min(tw(a2), tw(b2)) + (25 if a.endswith(',') or a.endswith(':') else 0)
            if sc > bs: bs = sc; best = k
    a = ' '.join(words[:best]); b = ' '.join(words[best:])
    return html.escape(a) + '<br>' + html.escape(b)
tocl = []
for hid, lvl, txt in toc:
    cls = {0: 'tp', 1: 'tc', 2: 'ts'}[lvl]
    tocl.append(f'<div class="{cls}"><a href="#{hid}"><span class="tt">{tocwrap(txt, lvl, lvl == 0).replace("&quot;", chr(34))}</span></a></div>')

TM_TXT = ('Robne marke, veb-sajtovi, nazivi proizvoda i usluga, kao i svaka druga intelektualna svojina koja se nalazi na slikama korišćenim u ovoj knjizi, '
          'pripadaju odgovarajućim kompanijama i zaštićeni su međunarodnim autorskim pravom. Slike koje sadrže robne marke, veb-sajtove, nazive proizvoda i usluga '
          'ili bilo koju drugu intelektualnu svojinu korišćene su kao konkretni primeri iz prakse ili radi dodatne jasnoće u objašnjenjima. One se ne smeju tumačiti '
          'kao preporuka ili podrška knjizi od strane odgovarajuće kompanije.')

CSSF = f"""
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Regular.ttf'); font-weight: 400; }}
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Bold.ttf'); font-weight: 700; }}
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Italic.ttf'); font-style: italic; }}
@page {{ size: 158mm 220mm; margin: 19.8mm 18.9mm 24.6mm 25.1mm; @bottom-right {{ content: counter(page); font: 11pt CG; vertical-align: top; padding-top: 4.2mm; }} }}
@page :left {{ margin: 19.8mm 25.1mm 24.6mm 18.9mm; @bottom-right {{ content: none; }} @bottom-left {{ content: counter(page); font: 11pt CG; vertical-align: top; padding-top: 4.2mm; }} }}
@page front {{ @bottom-right {{ content: none; }} @bottom-left {{ content: none; }} }}
@page front:left {{ @bottom-left {{ content: none; }} }}
@page full:left {{ @bottom-left {{ content: none; }} }}
@page full {{ @bottom-right {{ content: none; }} @bottom-left {{ content: none; }} }}
html {{ font-family: CG; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto; hyphenate-limit-chars: 6 3 3; }}
body {{ margin: 0; }}
p {{ margin: 0; padding-top: {FONT*0.36:.2f}pt; text-indent: 14pt; text-align: justify; orphans: 2; widows: 2; }}
p.bp {{ font-weight: 700; }}
p.num {{ text-indent: 0; padding-left: 14pt; }}
.li {{ position: relative; padding-left: 28pt; padding-top: {FONT*0.36:.2f}pt; text-align: left; orphans: 2; widows: 2; }}
.li::before {{ content: '•'; position: absolute; left: 14pt; }}
.pb {{ break-before: page; height: 0; }}
.h1 {{ font-size: 22pt; font-weight: 700; text-transform: uppercase; text-align: center; line-height: 1.18; margin: 0 4mm 9mm; hyphens: manual; break-after: avoid; }}
.h2 {{ font-size: 18pt; font-weight: 700; text-transform: uppercase; text-align: center; line-height: 1.17; margin: 0 4mm 6mm; hyphens: manual; break-after: avoid; }}
.h2.solo {{ margin-bottom: 7mm; }}
.h3 {{ font-size: 15pt; text-transform: uppercase; text-align: center; line-height: 1.13; margin: 7.5mm 3mm 4.5mm; hyphens: manual; break-after: avoid; }}
.h4.bh {{ text-indent: 14pt; margin: 3.2mm 0 .6mm; }}
.h4 {{ font-size: {FONT}pt; font-weight: 700; text-transform: uppercase; text-align: left; line-height: 1.18; margin: 4.5mm 0 1mm; hyphens: manual; break-after: avoid; }}
.callout {{ margin: 6mm 13mm 5mm; padding: 3.2mm 0; border-top: .6pt solid #000; border-bottom: .6pt solid #000; text-align: center; font-weight: 700; text-transform: uppercase; line-height: 1.18; hyphens: manual; break-inside: avoid; }}
.fig {{ margin: 3mm 0 3mm; break-inside: avoid; text-align: center; }}
.fig img {{ width: 100%; }}
.fullimg {{ page: full; height: 175mm; display: flex; align-items: center; justify-content: center; break-after: page; }}
.fullimg img {{ width: 113mm; }}
.fullimg.tbl img {{ width: auto; height: 172mm; }}
table.mt {{ width: 100%; border-collapse: collapse; margin: 3mm 0 3mm; font-size: {FONT-1}pt; line-height: 1.15; break-inside: avoid; }}
table.mt td, table.mt th {{ border: .6pt solid #000; padding: 1.6mm 2mm; vertical-align: top; text-align: left; hyphens: manual; }}
table.mt th {{ font-weight: 700; }}
section {{ }}
.front {{ page: front; }}
.title {{ text-align: center; height: 141mm; position: relative; padding-top: 34mm; }}
.title .t1 {{ font-size: 46pt; font-weight: 700; line-height: 1.02; }}
.title .t2 {{ font-size: 24pt; font-weight: 700; line-height: 1.2; }}
.title .orn {{ width: 52mm; margin: 6mm auto 5mm; display: block; }}
.title .s {{ font-size: 11.5pt; text-transform: uppercase; line-height: 1.3; hyphens: manual; }}
.title .pub {{ position: absolute; bottom: 0; width: 100%; font-size: 12pt; }}
.imprint {{ font-size: 10pt; line-height: 1.16; text-align: justify; hyphens: auto; }}
.imprint .gap {{ height: 70mm; }}
.imprint p {{ text-indent: 0; padding: 0; margin: 0 0 3.5mm; }}
.toc {{ page: front; }}
.toc h1 {{ font-size: 15pt; font-weight: 700; text-align: center; margin: 0 0 5mm; letter-spacing: .5pt; }}
.toc div {{ font-size: 11.2pt; line-height: 1.16; }}
.toc .tp {{ font-weight: 400; text-transform: uppercase; margin-top: 3.2mm; }}
.toc .tc {{ margin-top: .4mm; }}
.toc .ts {{ padding-left: 5mm; }}
.toc a {{ color: #000; text-decoration: none; display: block; }}
.toc a::after {{ content: leader('.') target-counter(attr(href), page); }}
.toc .tt {{ }}
.toc {{ counter-reset: none; }}
{fitcss}
"""

front = f"""<div class="front title"><div class="t1">REČI</div><div class="t2">KOJE</div><div class="t1">PRODAJU</div>
<img class="orn" src="{D}/img_bg/i-000.png"><div class="s">Tajne ubeđivanja za one koji žele<br>da osvoje poverenje ljudi<br>i pretvore ga u prihod</div>
<div class="pub">Izdavačka kuća Zlatni Ključ<br>Sofija 2026</div></div>
<div class="front imprint" style="break-before: page"><p>{TM_TXT}</p><div class="gap"></div>
<p><b>REČI KOJE PRODAJU</b><br>TAJNE UBEĐIVANJA ZA ONE KOJI ŽELE DA OSVOJE POVERENJE LJUDI I PRETVORE GA U PRIHOD</p>
<p>PRVO IZDANJE</p><p>Sofija 2026</p>
<p>Sva prava zadržana © Izdavačka kuća Zlatni Ključ, 2026<br>Molimo te da ne umnožavaš, ne kopiraš i ne distribuiraš sadržaj ove knjige ni na koji način bez izričite saglasnosti izdavača! Hvala!</p></div>
<div class="toc" style="break-before: page"><h1>SADRŽAJ</h1>{''.join(tocl)}</div>
"""
PAGE = f'<!DOCTYPE html><html lang="sr-Latn"><head><meta charset="utf-8"><title>{TITLE}</title><style>{CSSF}</style></head><body>{front}\n{body}</body></html>'
open(f'{D}/out/rs.html', 'w', encoding='utf-8').write(PAGE)
doc = HTML(f'{D}/out/rs.html', base_url=D).render()
doc.metadata.title = TITLE
# карта: глава -> страници, редове на последната страница
info = {'pages': len(doc.pages)}
json.dump(info, open(f'{D}/out/rs_info.json', 'w'))
doc.write_pdf(f'{D}/out/rs_body.pdf')
print('pages', len(doc.pages))
