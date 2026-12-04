"""Турски за начинаещи - тяло RS/RO (и BG речник за предпечата) от els.json + TM.
python3 build.py LANG [FONT] [LEAD] [NOTES]  ->  out/tur_<LANG>.html + out/tur_<LANG>.pdf"""
import sys, json, re, html, os, qrcode
from weasyprint import HTML
L = sys.argv[1]
FONT = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
LEAD = float(sys.argv[3]) if len(sys.argv) > 3 else 1.35
NOTES = int(sys.argv[4]) if len(sys.argv) > 4 else 0
ADJ = json.load(open(f'adj_{L}.json')) if os.path.exists(f'adj_{L}.json') else {}  # {"c12": 1.38} - междуредие по глава (самотни редове)   # брой страници „Бележки“ преди бонуса (донагласяне на броя)
E = json.load(open('els.json'))
TM = {} if L == 'bg' else json.load(open(f'tr/tm_{L}.json'))
T = lambda s: TM.get(s, s) if L != 'bg' else s

C = {
 'rs': dict(title='Turski jezik za početnike', t1='TURSKI JEZIK', t2='ZA POČETNIKE',
            sub='Lak turski za putovanja i svakodnevne razgovore - bez komplikovane gramatike',
            city='Sofija, 2026', pub='Izdavačka kuća Zlatni Ključ', toc='Sadržaj', ed='Prvo izdanje', isbn='',
            disc='Robne marke, veb-sajtovi, nazivi proizvoda i usluga, kao i svaka druga intelektualna svojina koja se nalazi na slikama korišćenim u ovoj knjizi, pripadaju odgovarajućim kompanijama i zaštićeni su međunarodnim autorskim pravom. Slike su korišćene kao konkretni primeri iz prakse ili radi dodatne jasnoće u objašnjenjima i ne treba ih tumačiti kao preporuku ili podršku knjizi od strane odgovarajuće kompanije.',
            rights='Sva prava zadržana © Izdavačka kuća Zlatni Ključ, 2026', ask='Molimo te da ne umnožavaš, ne kopiraš i ne distribuiraš sadržaj ove knjige ni na koji način bez izričite saglasnosti izdavača! Hvala!',
            notes='BELEŠKE', th=('Sadašnje vreme', 'Prošlo vreme', 'Buduće vreme'),
            tr=[('Çalışıyorum.', 'Radim.', 'Çalıştım.', 'Radio sam.', 'Çalışacağım.', 'Radiću.'),
                ('İçiyorum.', 'Pijem.', 'İçtim.', 'Pio sam.', 'İçeceğim.', 'Piću.'),
                ('Gidiyorum.', 'Idem.', 'Gittim.', 'Otišao sam.', 'Gideceğim.', 'Otići ću.')],
            bonus_k='BONUS', bonus_t='3 PDF materijala na poklon',
            bonus_p='Uz knjigu dobijaš i tri praktična PDF dodatka: 100 najkorisnijih izraza za putovanje, turski jelovnik sa prevodom i vodič za izgovor.',
            bonus_q='Skeniraj QR kod dole desno kamerom telefona i otvori PDF bonuse.',
            bonus_url='https://drive.google.com/drive/folders/1PG8js__5bScdbsEzRi4IhJHrErXGAKIq',
            ad_t1='Turski jezik', ad_t2='za početnike', ad_s='Lak turski za putovanja i svakodnevne razgovore - bez komplikovane gramatike.',
            ad_b=('Korisne fraze za putovanja', 'Svakodnevni razgovori', 'Vežbanje od prve lekcije'), ad_cta='Upiši se sada!',
            ad_url='https://rsturski.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=TURKISH_RS', lang='sr-Latn'),
 'ro': dict(title='Limba turcă pentru începători', t1='LIMBA TURCĂ', t2='PENTRU ÎNCEPĂTORI',
            sub='Turcă ușoară pentru călătorii și conversații de zi cu zi - fără gramatică complicată',
            city='Sofia, 2026', pub='Golden Key Publishing Ltd.', toc='Cuprins', ed='Prima ediție', isbn='',
            disc='Mărcile comerciale, site-urile web, denumirile produselor și serviciilor, precum și orice altă proprietate intelectuală inclusă în imaginile folosite în această carte aparțin companiilor respective și sunt protejate de legislația internațională privind drepturile de autor. Imaginile sunt folosite ca exemple concrete din practică sau pentru mai multă claritate în explicații și nu trebuie interpretate ca o recomandare sau o susținere a cărții din partea companiei respective.',
            rights='Toate drepturile rezervate © Golden Key Publishing Ltd., 2026', ask='Te rugăm să nu reproduci, să nu copiezi și să nu distribui conținutul acestei cărți în niciun fel fără acordul expres al editurii! Mulțumim!',
            notes='NOTIȚE', th=('Prezent', 'Trecut', 'Viitor'),
            tr=[('Çalışıyorum.', 'Lucrez.', 'Çalıştım.', 'Am lucrat.', 'Çalışacağım.', 'Voi lucra.'),
                ('İçiyorum.', 'Beau.', 'İçtim.', 'Am băut.', 'İçeceğim.', 'Voi bea.'),
                ('Gidiyorum.', 'Merg.', 'Gittim.', 'Am mers.', 'Gideceğim.', 'Voi merge.')],
            bonus_k='BONUS', bonus_t='3 materiale PDF cadou',
            bonus_p='Pe lângă carte, primești trei materiale PDF practice: 100 de expresii utile pentru călătorii, un meniu turcesc cu traducere și un ghid de pronunție.',
            bonus_q='Scanează codul QR din dreapta jos cu camera telefonului și deschide bonusurile PDF.',
            bonus_url='https://drive.google.com/drive/folders/1WJZNT7bVPai-0ZMK6aorypouOwyKtfce',
            ad_t1='Limba turcă', ad_t2='pentru începători', ad_s='Turcă ușoară pentru călătorii și conversații de zi cu zi - fără gramatică complicată.',
            ad_b=('Fraze utile pentru călătorii', 'Conversații de zi cu zi', 'Exercițiu din prima lecție'), ad_cta='Înscrie-te acum!',
            ad_url='https://roturkish.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=TURKISH_RO', lang='ro'),
}
C['bg'] = dict(C['rs'], title='Турски език за начинаещи', t1='ТУРСКИ ЕЗИК', t2='ЗА НАЧИНАЕЩИ', toc='Съдържание', lang='bg')
K = C[L]
IMGD = 'img' if L == 'bg' else f'img_{L}'


def qrsvg(url, mm):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); q.add_data(url); q.make(fit=True); n = q.modules_count
    return (f'<svg viewBox="0 0 {n} {n}" style="width:{mm}mm;height:{mm}mm;display:block" shape-rendering="crispEdges"><g fill="#000">'
            + ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(q.modules) for c, v in enumerate(row) if v) + '</g></svg>')


def fixb(s):  # слепени <b>…</b> <b>…</b> и интервали в края на bold
    s = re.sub(r'</b>(\s*)<b>', r'\1', s)
    s = re.sub(r'\s+</b>', '</b> ', s); s = re.sub(r'<b>\s+', ' <b>', s)
    s = re.sub(r'\s{2,}', ' ', s).strip()
    return s


TBL = range(1100, 1114)
for _k in TBL: E[_k]['_tbl'] = _k
body = []; toc = []; aid = 0; imgs = {}
for f in sorted(os.listdir(IMGD)):
    imgs[int(f.split('-')[1])] = f
i = 0; boxbuf = []; open_chap = False
def flush_box():
    global boxbuf
    if boxbuf:
        body.append('<div class="box">' + ''.join(boxbuf) + '</div>'); boxbuf = []
while i < len(E):
    x = E[i]
    if x.get('_tbl'):
        if x['_tbl'] == TBL[0]:
            flush_box()
            th = ''.join(f'<th>{h}</th>' for h in K['th'])
            rows = ''.join('<tr>' + ''.join(f'<td><b>{a}</b><br>{b}</td>' for a, b in zip(r[0::2], r[1::2])) + '</tr>' for r in K['tr'])
            body.append(f'<table class="keep tense"><thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table>')
        i += 1; continue
    if x['t'] != 'p' or not x.get('box'): flush_box()
    if x['t'] == 'H':
        if x['text'] == 'ПРИЛОЖЕНИЯ' and E[i + 1]['t'] == 'img':  # картинката отива преди, „Приложения“ - като част над Приложение 1
            E[i], E[i + 1] = E[i + 1], dict(x, cls='H1'); continue
        t = T(x['text']); aid += 1
        if open_chap: body.append('</div>')
        open_chap = True; nch = len(toc)
        if x['cls'] == 'H1':
            body.append(f'<section class="chap"><div class="part" id="a{aid}">{html.escape(t)}</div>')
            toc.append(('p', aid, t)); i += 1
            # главата след частта е на същата страница
            y = E[i]; t2 = T(y['text']); aid += 1
            m = re.match(r'^(\S+ \d+\.)\s+(.*)$', t2)
            body.append(f'<div class="cnum">{m.group(1)}</div><div class="cname" id="a{aid}">{html.escape(m.group(2))}</div>' if m else f'<div class="cname" id="a{aid}">{html.escape(t2)}</div>')
            body.append('</section>'); toc.append(('c', aid, t2)); body.append(f'<div class="cc" id="c{nch}">'); i += 1; continue
        m = re.match(r'^(\S+ \d+\.)\s+(.*)$', t)
        body.append(f'<section class="chap"><div class="cnum" id="a{aid}">{m.group(1)}</div><div class="cname">{html.escape(m.group(2))}</div></section>' if m
                    else f'<section class="chap"><div class="cname" id="a{aid}">{html.escape(t)}</div></section>')
        toc.append(('c', aid, t)); body.append(f'<div class="cc" id="c{nch}">'); i += 1; continue
    if x['t'] == 'h2':
        body.append(f'<div class="h2">{html.escape(T(x["text"]))}</div>'); i += 1; continue
    if x['t'] == 'img':
        x0, y0, x1, y1 = x['bbox']; f = imgs[x['p']]
        full = (y1 - y0) > 400
        k = ADJ.get(f'd{x["p"]}', 0)
        if k and not x.get('_moved'):  # картинката на цяла страница се мести с k елемента напред (без полупразна страница преди нея)
            j = i + 1; c = 0
            while c < k and j < len(E) and E[j]['t'] in ('p', 'h2'): j += 1; c += 1
            E.insert(j, dict(x, _moved=True)); i += 1; continue
        endc = i + 1 >= len(E) or E[i + 1]['t'] == 'H'
        fh = ADJ.get(f'f{x["p"]}')  # картинка в края на глава: смалена, за да влезе на страницата с последните редове
        sty = f' style="break-before:auto;height:{fh}mm"' if fh else ''
        ist = f' style="max-height:{fh}mm"' if fh else ''
        body.append(f'<div class="{"imgfull" if full else "imgp"}" data-p="{x["p"]}" data-end="{int(endc)}"{sty}><img src="{IMGD}/{f}"{ist}></div>'); i += 1; continue
    # параграф
    out = []
    if not x['lines']: i += 1; continue
    ln0 = x['lines'][0]
    prv = E[i - 1] if i else {}
    if ln0.startswith('- ') and prv.get('t') == 'p' and not prv['lines'][-1].rstrip().endswith(':'):
        tgt = boxbuf if x.get('box') else body
        if tgt and tgt[-1].startswith('<div class="p'):  # „- превод“, откъснат на нов ред в BG PDF - продължение на предишния ред
            tgt[-1] = tgt[-1][:-6] + ' ' + fixb(T(ln0)) + '</div>'
            x = dict(x, lines=x['lines'][1:])
    for ln in x['lines']:
        if re.fullmatch(r'_+', ln.strip()):
            out.append('<div class="wl"></div>'); continue
        s = fixb(T(ln))
        if s.startswith('•'):
            out.append(f'<div class="bullet">{s.lstrip("• ").strip()}</div>')
        elif re.fullmatch(r'<b>[^<]+</b>', s) and re.sub(r'<[^>]+>', '', s).upper() == re.sub(r'<[^>]+>', '', s) and not x.get('box'):
            out.append(f'<div class="p mh">{s}</div>')  # мини заглавие с главни букви - не остава последен ред
        else:
            out.append(f'<div class="p">{s}</div>')
    if x.get('box'): boxbuf.extend(out)
    else: body.extend(out)
    i += 1
flush_box()
if open_chap: body.append('</div>')
BODY = '\n'.join(body)
# главите започват на нова страница; частта и главата са в една секция
if L == 'ro':  # турските думи с ş (седила) в lang="tr": иначе Lora с lang=ro (locl) ги рисува със запетайка като румънското ș
    TRW = re.compile(r"[\wçğıöüÇĞİÖÜâ']*[şŞ][\wçğıöüÇĞİÖÜşŞâ']*")
    BODY = TRW.sub(lambda m: f'<span lang="tr">{m.group(0)}</span>', BODY)
toc_html = ''.join(f'<li class="t{k}"><a href="#a{a}">{html.escape(t)}</a></li>' for k, a, t in toc)
if L == 'ro': toc_html = TRW.sub(lambda m: f'<span lang="tr">{m.group(0)}</span>', toc_html)

LINE_MM = 8.2
notes = ''.join(f'<section class="notes"><div class="nt">{K["notes"]}</div>' + '<div class="ln"></div>' * 19 + '</section>' for _ in range(NOTES))
bonus = f"""<section class="bonuspg"><div class="btxt"><div class="k">{K['bonus_k']}</div><div class="t">{K['bonus_t']}</div>
<div class="d">{K['bonus_p']}</div><div class="q">{K['bonus_q']}</div></div>
<div class="tab b"><div class="qr">{qrsvg(K['bonus_url'], 20)}</div></div></section>"""
ICO = ['<path d="M2 16l20-6-20-6v5l14 1-14 1z" fill="#fff"/>',
       '<path d="M4 5h16v11H9l-5 4z" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>',
       '<path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>']
blt = ''.join(f'<div class="ab"><span class="ai"><svg viewBox="0 0 24 24">{ICO[k]}</svg></span><span>{b}</span></div>' for k, b in enumerate(K['ad_b']))
ad = f"""<section class="adpg"><div class="atxt"><div class="t1">{K['ad_t1']}</div><div class="t2">{K['ad_t2']}</div>
<div class="s">{K['ad_s']}</div>{blt}</div>
<div class="cta">{K['ad_cta']}</div><div class="tab a"><div class="qr">{qrsvg(K['ad_url'], 24)}</div></div></section>"""
last = (f'<section class="last"><div class="t">{K["title"]}</div><div>{K["sub"]}</div><br><div>{K["ed"]}</div>'
        f'<div>{K["isbn"]}</div><div>{K["city"]}</div><br><div>{K["rights"]}</div></section>') if L == 'ro' else ''
front = f"""<section class="front title"><div class="t">{K['t1']}<br>{K['t2']}</div><div class="s">{K['sub']}</div><div class="pub">{K['pub']}<br>{K['city']}</div></section>
<section class="front imprint"><div class="p">{K['disc']}</div><div class="p"><b>{K['title'].upper()}</b><br>{K['sub']}</div><div class="p">{K['ed']}</div>
<div class="p">{(K['isbn'] + '<br>') if K['isbn'] else ''}{K['city']}</div><div class="p">{K['rights']}<br>{K['ask']}</div></section>
<section class="toc"><div class="cname">{K['toc']}</div><ul>{toc_html}</ul></section>"""

css = f"""
@page {{ size: 148mm 210mm; bleed: 5mm; margin: 15mm 14mm 16mm 14mm; @bottom-center {{ content: counter(page); font: 8.5pt Inter; }} }}
@page :left {{ margin-left: 14mm; margin-right: 19mm; }} @page :right {{ margin-left: 19mm; margin-right: 14mm; }}
@page nonum {{ @bottom-center {{ content: none; }} }}
@page bonus {{ margin: 0; background: url(gen/bonus_bg.png) no-repeat 0 0 / 158mm 220mm; @bottom-center {{ content: none; }} }}
@page ad {{ margin: 0; background: url(gen/ad_bg.png) no-repeat 0 0 / 158mm 220mm; @bottom-center {{ content: none; }} }}
html {{ font-family: Lora; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto; hyphenate-limit-chars: 6 3 3; }} body {{ margin: 0; }}
.p {{ margin: 0 0 .45em; text-align: justify; orphans: 2; widows: 2; }}
.bullet {{ margin: 0 0 .2em; padding-left: 1.1em; text-indent: -.8em; orphans: 2; widows: 2; }} .bullet::before {{ content: '•'; display: inline-block; width: .8em; text-indent: 0; }}
.h2 {{ font: 700 1.08em/1.25 Inter; margin: 1em 0 .45em; break-after: avoid; hyphens: manual; }}
.chap {{ break-before: page; margin-bottom: 4mm; }}
.part {{ font: 800 1.05em/1.25 Inter; letter-spacing: .04em; text-transform: uppercase; padding-bottom: 2mm; margin: 2mm 0 6mm; border-bottom: .6pt solid #000; hyphens: manual; }}
.cnum {{ font: 700 8.5pt Inter; letter-spacing: .18em; text-transform: uppercase; margin: 2mm 0 1.5mm; }}
.cname {{ font: 800 17pt/1.12 Inter; hyphens: manual; padding-bottom: 3mm; border-bottom: 1.2pt solid #000; break-after: avoid; }}
.box {{ background: #ececec; border-radius: 2mm; padding: 2.6mm 3.4mm 1.6mm; margin: .5em 0 .8em; break-inside: avoid; font-size: .94em; }}
.box .p:first-child {{ font-family: Inter; font-size: .92em; letter-spacing: .03em; }}
.mh {{ break-after: avoid; margin-top: .7em; }} .wl {{ height: 7mm; border-bottom: .5pt solid #555; }}
.imgp {{ margin: .5em 0 .7em; break-inside: avoid; }} .imgp img {{ display: block; width: 100%; }}
.imgfull {{ break-before: page; break-after: page; height: 178mm; display: flex; align-items: center; justify-content: center; }}
.imgfull img {{ max-width: 100%; max-height: 178mm; display: block; margin: 0 auto; }}
table.tense {{ border-collapse: collapse; width: 100%; font-size: .88em; line-height: 1.3; margin: .3em 0 .8em; break-inside: avoid; }}
table.tense td, table.tense th {{ border: .4pt solid #000; padding: 1.6pt 4pt; text-align: left; vertical-align: top; }}
table.tense th {{ background: #e3e3e3; font: 700 .92em Inter; }}
.front {{ page: nonum; break-after: page; }}
.title {{ text-align: center; padding-top: 42mm; height: 150mm; position: relative; }}
.title .t {{ font: 800 22pt/1.15 Inter; hyphens: none; }} .title .s {{ font: 400 10.5pt/1.4 Lora; margin: 7mm 6mm 0; hyphens: none; }}
.title .pub {{ position: absolute; bottom: 0; width: 100%; font: 400 10pt Inter; }}
.imprint {{ font-size: 8pt; line-height: 1.45; padding-top: 62mm; hyphens: manual; }} .imprint .p {{ text-align: left; }}
.toc {{ page: nonum; }} .toc .cname {{ font-size: 18pt; margin-bottom: 3mm; }}
.toc ul {{ list-style: none; padding: 0; font-size: 8.05pt; line-height: 1.4; hyphens: manual; }}
.toc li.tp {{ font: 800 .96em Inter; margin-top: .75em; }} .toc li.tc {{ margin-left: 3mm; }}
.toc a {{ color: #000; text-decoration: none; }} .toc a::after {{ content: leader('.') target-counter(attr(href), page); }}
.notes {{ break-before: page; }} .notes .nt {{ font: 800 17pt/1.12 Inter; padding-bottom: 3mm; border-bottom: 1.2pt solid #000; margin-bottom: 2mm; }} .notes .ln {{ height: {LINE_MM}mm; border-bottom: .5pt solid #777; }}
.bonuspg, .adpg {{ break-before: page; height: 210mm; position: relative; }}
.bonuspg {{ page: bonus; }} .adpg {{ page: ad; }}
.btxt {{ position: absolute; left: 11mm; right: 11mm; top: 9mm; text-align: center; font-family: Inter; }}
.btxt .k {{ font: 700 8.5pt Inter; letter-spacing: .25em; }} .btxt .t {{ font: 800 18pt/1.1 Inter; margin: 1.2mm 0 2.4mm; }}
.btxt .d {{ font: 400 9pt/1.35 Lora; }} .btxt .q {{ font: 600 8.2pt/1.3 Inter; margin-top: 2mm; }}
.tab {{ position: absolute; right: -5mm; bottom: -5mm; background: #fff; border-top-left-radius: 4mm; }}
.tab.b {{ width: 34mm; height: 40mm; }} .tab.b .qr {{ position: absolute; left: 5mm; top: 5mm; }}
.tab.a {{ width: 39mm; height: 50mm; }} .tab.a .qr {{ position: absolute; left: 5mm; top: 5.5mm; }}
.atxt {{ position: absolute; left: 53mm; right: 8mm; top: 9mm; font-family: Inter; }}
.atxt .t1 {{ display: inline-block; background: #111; color: #fff; font: 800 23pt/1.15 Inter; padding: 1.2mm 3.5mm 1.8mm; transform: rotate(-2deg); }}
.atxt .t2 {{ font: 700 16pt/1.1 Inter; margin: 2.5mm 0 0 8mm; text-decoration: underline; text-decoration-thickness: 1.4pt; text-underline-offset: 2pt; }}
.atxt .s {{ font: 600 9.6pt/1.35 Inter; margin: 5mm 0 4mm; }}
.ab {{ display: flex; align-items: center; gap: 2.6mm; margin: 0 0 2.6mm 25mm; font: 500 9pt/1.25 Inter; }}
.ai {{ flex: none; width: 8mm; height: 8mm; border-radius: 50%; background: #111; display: flex; align-items: center; justify-content: center; }} .ai svg {{ width: 4.6mm; height: 4.6mm; }}
.cta {{ position: absolute; right: 9mm; bottom: 48mm; background: #111; color: #fff; font: 800 11pt Inter; padding: 1.6mm 3.4mm; transform: rotate(-4deg); }}
.last {{ page: nonum; break-before: page; text-align: center; padding-top: 55mm; font: 400 9pt/1.5 Inter; }} .last .t {{ font-weight: 800; font-size: 11.5pt; text-transform: uppercase; }}
"""
css += ''.join(f'#{k} {{ line-height: {round(LEAD + v, 3)}; }}' for k, v in ADJ.items() if k.startswith('c'))  # в adj: отклонение от LEAD
css += ''.join(f'#c{k[1:]} {{ font-size: {round(FONT + v, 2)}pt; }}' for k, v in ADJ.items() if k.startswith('z'))  # и шрифт по глава
PAGE = (f'<!doctype html><html lang="{K["lang"]}"><head><meta charset="utf-8"><title>{K["title"]}</title><style>{css}</style></head>'
        f'<body>{front}<main>{BODY}</main>{notes}{bonus}{ad}{last}</body></html>')
os.makedirs('out', exist_ok=True)
open(f'tur_{L}.html', 'w').write(PAGE)
doc = HTML(f'tur_{L}.html', base_url='.').render()
doc.write_pdf(f'out/tur_{L}.pdf')
print(L, FONT, LEAD, NOTES, 'pages', len(doc.pages))

# --- разбор по страници за fit.py: глава, редове, картинки ---
from weasyprint.formatting_structure import boxes as B
def walk(b, cc=None):
    el = getattr(b, 'element', None)
    if el is not None and el.get('class') == 'cc': cc = el.get('id')
    yield b, cc
    for c in getattr(b, 'children', []) or []: yield from walk(c, cc)
info = []
for p in doc.pages:
    ch = set(); lines = 0; img = False; ip = None; iend = False
    for b, cc in walk(p._page_box):
        if cc: ch.add(cc)
        el = getattr(b, 'element', None)
        if el is not None and el.get('data-p'): ip = int(el.get('data-p')); iend = el.get('data-end') == '1'
        if el is not None and el.get('class') == 'wl' and isinstance(b, B.BlockBox): lines += 1
        if isinstance(b, B.LineBox) and cc: lines += 1
        if isinstance(b, B.InlineReplacedBox) or isinstance(b, B.BlockReplacedBox): img = True
    info.append(dict(ch=sorted(ch), lines=lines, img=img, ip=ip, iend=iend))
json.dump(info, open(f'out/pages_{L}.json', 'w'))
