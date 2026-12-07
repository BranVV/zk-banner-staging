"""Предпечатна проверка (preflight) на готов PDF за печат.
Употреба: python3 preflight.py PDF LANG [HTML]
  LANG: bg | rs | ro | hr   HTML: крайният HTML на тялото (за таблици, иконки, номерация)
Изход: таблица „правило - мина / не мина“; код 1, ако има НЕ МИНА (тогава файлът не се предава).
Всяко ново правило от процеса, което може да се провери с код, се добавя тук."""
import sys, re, subprocess, os, json, collections, tempfile, glob
from concurrent.futures import ThreadPoolExecutor
import pikepdf, numpy as np, cv2
from PIL import Image

MARKETS = {
    'bg': dict(pages=162, isbn='978-619-7808-29-2', ad=['zlatenkluch.eu'], bonus=['drive.google.com'], cyr_ok=True,
               proj=r'ПРОЕКТ', toc='СЪДЪРЖАНИЕ'),
    'ro': dict(pages=162, isbn='978-619-7808-40-7', ad=['mobilier.zlatenkluch.eu/course-sales-page', 'utm_source=book'],
               bonus=['114RdrrIaSCX8ppzW2_YssxC0d2yQO9RK'], cyr_ok=False, proj=r'PROIECT', toc='CUPRINS'),
    'rs': dict(pages=160, isbn=None, ad=['rsmebeli.zlatenkluch.eu/course-sales-page', 'utm_source=book'],
               bonus=['1z4qZk7EtnbHNwHPFQhkucRuwNDWcyRZn'], cyr_ok=False, proj=r'PROJEKAT', toc='SADRŽAJ'),
    'hr': dict(pages=162, isbn=None, ad=['zlatenkluch.eu'], bonus=['drive.google.com'], cyr_ok=False,
               proj=r'PROJEKT', toc='SADRŽAJ'),
}
PDF, L = sys.argv[1], sys.argv[2]; HTMLF = sys.argv[3] if len(sys.argv) > 3 else None
M = dict(MARKETS[L]); MM = 72 / 25.4
if 'PREFLIGHT_ISBN' in os.environ: M['isbn'] = os.environ['PREFLIGHT_ISBN'] or None
if os.environ.get('PREFLIGHT_BONUS'): M['bonus'] = os.environ['PREFLIGHT_BONUS'].split(',')
if os.environ.get('PREFLIGHT_AD'): M['ad'] = os.environ['PREFLIGHT_AD'].split(',')
res = []  # (група, правило, статус, детайл)
def rep(g, rule, ok, det='', warn=False):
    res.append((g, rule, 'МИНА' if ok else ('ВНИМАНИЕ' if warn else 'НЕ МИНА'), det))

pdf = pikepdf.open(PDF); N = len(pdf.pages)
def ptext(i, layout=False):
    a = ['pdftotext', '-f', str(i), '-l', str(i)] + (['-layout'] if layout else []) + [PDF, '-']
    return subprocess.run(a, capture_output=True, text=True).stdout
TX = [None] + [ptext(i) for i in range(1, N + 1)]
TXL = [None] + [ptext(i, True) for i in range(1, N + 1)]
ALL = '\n'.join(TX[1:])
NORM = lambda x: re.sub(r'\s+', '', x).upper()

# ---------- ПЕЧАТ ----------
rgb_ops = 0; rgb_cs = 0; seen = set()
def walk_cs(o):
    global rgb_ops, rgb_cs
    if o.objgen in seen and o.objgen != (0, 0): return
    seen.add(o.objgen)
    for ops, op in pikepdf.parse_content_stream(o):
        if str(op) in ('rg', 'RG'): rgb_ops += 1
    r = o.get('/Resources')
    if r is not None:
        for cs in (r.get('/ColorSpace') or {}).values():
            if 'RGB' in str(cs): rgb_cs += 1
        for x in (r.get('/XObject') or {}).values():
            if x.get('/Subtype') == '/Form': walk_cs(x)
            elif 'RGB' in str(x.get('/ColorSpace')): rgb_cs += 1
for pg in pdf.pages:
    walk_cs(pg.obj)
    pg.contents_coalesce() if False else None
    for ops, op in pikepdf.parse_content_stream(pg):
        if str(op) in ('rg', 'RG'): rgb_ops += 1
    r = pg.obj.get('/Resources')
    if r is not None:
        for x in (r.get('/XObject') or {}).values():
            if x.get('/Subtype') == '/Form': walk_cs(x)
            elif 'RGB' in str(x.get('/ColorSpace')): rgb_cs += 1
rep('Печат', 'Цветове: само CMYK/сиво, без RGB', rgb_ops == 0 and rgb_cs == 0,
    f'{rgb_ops} RGB команди, {rgb_cs} RGB цветови пространства' if (rgb_ops or rgb_cs) else '')
rep('Печат', f'Брой страници = {M["pages"]}', N == M['pages'], f'{N} стр.')
bad = []
for i, pg in enumerate(pdf.pages, 1):
    mb = [float(v) for v in pg.mediabox]; tb = [float(v) for v in (pg.obj.get('/TrimBox') or pg.mediabox)]
    w, h = (tb[2] - tb[0]) / MM, (tb[3] - tb[1]) / MM
    bl = min(tb[0] - mb[0], tb[1] - mb[1], mb[2] - tb[2], mb[3] - tb[3]) / MM
    if abs(w - 148) > .5 or abs(h - 210) > .5 or bl < 4.9: bad.append(f'{i}: {w:.1f}×{h:.1f} bleed {bl:.1f}')
rep('Печат', 'A5 148×210 мм с bleed 5 мм на всяка страница', not bad, '; '.join(bad[:5]))
lst = subprocess.run(['pdfimages', '-list', PDF], capture_output=True, text=True).stdout.split('\n')[2:]
skew, low = [], []
for l in lst:
    c = l.split()
    if len(c) < 14 or c[2] == 'smask': continue
    xp, yp = float(c[12]), float(c[13])
    if abs(xp - yp) / max(xp, yp) > .02: skew.append(f'стр.{c[0]} ({xp:.0f}/{yp:.0f})')
    if min(xp, yp) < 150: low.append(f'стр.{c[0]} ({min(xp, yp):.0f} ppi)')
rep('Печат', 'Картинките не са разкривени (x-ppi = y-ppi)', not skew, ', '.join(skew[:8]))
rep('Печат', 'Резолюция на картинките ≥ 150 ppi', not low, ', '.join(sorted(set(low))[:8]), warn=True)

# ---------- НАБОР ----------
partok = ('ЧАСТ ', 'DEO ', 'PARTEA ', 'DIO ', 'СПРАВОЧНИК', 'БЕЛЕЖКИ', 'BELEŠKE', 'BILJEŠKE', 'NOTIȚE')  # + страници за бележки (Турски, 04.12.2026)
orph = []
imgpages = collections.Counter(int(l.split()[0]) for l in lst if len(l.split()) > 2)
for i in range(1, N + 1):
    lines = [l for l in TXL[i].split('\n') if l.strip() and not re.fullmatch(r'\s*\d{1,3}\s*', l)]
    if 0 < len(lines) <= 3 and not imgpages[i] and not NORM(lines[0]).startswith(tuple(NORM(x) for x in partok)):
        orph.append(f'стр.{i}: „{lines[0].strip()[:40]}“')
rep('Набор', 'Няма страница с 1-3 самотни реда', not orph, '; '.join(orph))
heads = set()
if HTMLF:
    H = open(HTMLF, encoding='utf-8').read()
    heads = {NORM(re.sub(r'<[^>]+>', '', h)) for h in re.findall(r'<(?:div|span) class="(?:h1|h2|h3|h4|sec|cnum|cname|sk|st|lt)"[^>]*>(.*?)</(?:div|span)>', H)} - {''}
hb = []
for i in range(1, N + 1):
    lines = [l.strip() for l in TX[i].split('\n') if l.strip() and not re.fullmatch(r'\d{1,3}', l.strip())]
    if lines and NORM(lines[-1]) in heads:
        # заглавие, под което на същата страница стои картинката към него, не е „заглавие най-долу“ (Просто нарисувай RS, 04.12.2026)
        try:
            import fitz
            _p = fitz.open(PDF)[i - 1]; _r = _p.search_for(lines[-1][:30])
            if _r and any(im['bbox'][1] >= _r[-1].y1 - 1 for im in _p.get_image_info()): continue
        except Exception: pass
        hb.append(f'стр.{i}: „{lines[-1][:40]}“')
rep('Набор', 'Няма заглавие като последен ред на страница', not hb if HTMLF else False, '; '.join(hb) if HTMLF else 'няма HTML - не е проверено')
rep('Набор', 'Няма дълго тире (—)', '—' not in ALL, f'{ALL.count("—")} бр.')
junk = [k for k in ('**', '{width', '<div', '</', '](', '{.') if k in ALL] + (['\\'] if re.search(r'\\[A-Za-z{]', ALL) else [])  # „\ \ \“ като пример за коси линии е съдържание
rep('Набор', 'Няма технически остатъци (**, {width…}, тагове)', not junk, ' '.join(junk))
if HTMLF:
    try:
        from weasyprint import HTML as WH
        doc = WH(HTMLF, base_url=os.path.dirname(HTMLF) or '.').render()
        def walk(b):
            yield b
            for c in getattr(b, 'children', []) or []: yield from walk(c)
        tabs = {}
        for i, p in enumerate(doc.pages):
            for b in walk(p._page_box):
                el = getattr(b, 'element', None)
                if el is not None and el.tag == 'table': tabs.setdefault(id(el), [el, set()])[1].add(i + 1)
        sp = [f'стр.{"-".join(map(str, sorted(pp)))} ({len(el.findall(".//tr"))} реда)' for el, pp in tabs.values() if len(pp) > 1]
        rep('Набор', 'Няма таблица, разделена на 2 страници', not sp, '; '.join(sp))
    except Exception as e:
        rep('Набор', 'Няма таблица, разделена на 2 страници', False, f'не може да се провери: {e}')
    # еднакви иконки подред
    parts = re.split(r'(<div class="h3"><svg[^>]*>.*?</svg>)', H)
    dup = []; last = None; dist = 0
    for seg in parts:
        if seg.startswith('<div class="h3"><svg'):
            sig = re.sub(r'\s+', '', re.sub(r'<svg[^>]*>', '', seg))
            if last is not None and sig == last and dist < 700:
                nxt = parts[parts.index(seg) + 1] if parts.index(seg) + 1 < len(parts) else ''
                dup.append(re.sub(r'<[^>]+>', '', nxt)[:35])
            last = sig; dist = 0
        else:
            dist += len(re.sub(r'<[^>]+>', '', seg))
    rep('Набор', 'Няма две еднакви иконки една след друга', not dup, '; '.join(dup))
else:
    rep('Набор', 'Таблици и иконки', False, 'няма HTML - не е проверено')

# ---------- СЪДЪРЖАНИЕ И НОМЕРА ----------
pn = []
for i in range(1, N + 1):
    nums = re.findall(r'^\s*(\d{1,3})\s*$', TXL[i], re.M)
    if nums and int(nums[-1]) != i: pn.append(f'стр.{i} е номерирана {nums[-1]}')
rep('Номера', 'Номерата на страниците съвпадат с реалните', not pn, '; '.join(pn[:6]))
tocp = [i for i in range(1, 8) if NORM(M['toc']) in NORM(TX[i])]
tb = []; nt = 0; proj_start = {}
for i in tocp[:1] + [j for j in range(tocp[0] + 1, tocp[0] + 3) if j <= N and re.search(r'\.{5,}\s*\d+', TXL[j])] if tocp else []:
    for l in TXL[i].split('\n'):
        m = re.match(r'\s*(.+?)\s*(?:\.\s*){3,}\s*(\d{1,3})\s*$', l)
        if not m: continue
        nt += 1; title, pg = m.group(1).strip(), int(m.group(2))
        mp = re.match(r'(\d{1,2})\.\s', title)
        if mp: proj_start[int(mp.group(1))] = pg
        key = NORM(re.sub(r'^\d+\.?\s*', '', title.split('·')[-1]))[:18]
        if not (1 <= pg <= N) or key not in NORM(TX[pg]): tb.append(f'„{title[:35]}“ → {pg}')
rep('Номера', 'Всеки ред от съдържанието сочи вярната страница', bool(tocp) and nt > 5 and not tb,
    (f'{nt} реда; ' if nt else 'съдържанието не е намерено; ') + '; '.join(tb[:6]))
if HTMLF:
    nums = [int(x) for x in re.findall(r'<div class="ph" id="P\d+"><div class="num">(\d+)</div>', H)]
    ids = [int(x) for x in re.findall(r'<div class="ph" id="P(\d+)"', H)]
    trk = [int(x) for x in re.findall(r'<table class="trk[^"]*">.*?</table>', H, re.S) and
           re.findall(r'<tr><td[^>]*>(\d+)</td>', ''.join(re.findall(r'<table class="trk[^"]*">.*?</table>', H, re.S)))]
    if not nums and 'class="lnum"' in H:
        nums = [int(x) for x in re.findall(r'<span class="lnum">(\d+)</span>', H)]
        trk = [int(x) for x in re.findall(r'<tr><td>(\d+)</td>', ''.join(re.findall(r'<table class="trk[^"]*">.*?</table>', H, re.S)))]
        seq = list(range(1, len(nums) + 1))
        okp = nums == seq and trk == seq and sorted(proj_start) == seq
        rep('Номера', 'Уроците са 1..N поред (заглавия, съдържание, дневник)', okp,
            f'{len(nums)} урока' + ('' if okp else f'; заглавия {nums[:5]}…, съдържание {sorted(proj_start)[:5]}…, дневник {trk[:5]}…'))
        proj_start = {}  # „ПРОЕКТ NN“ в картинките не важи за тази книга
    else:
        seq = list(range(1, len(nums) + 1))
        okp = nums == seq and (not trk or trk == seq) and sorted(proj_start) == seq
        rep('Номера', 'Проектите са 1..N поред (заглавия, съдържание, дневник)', okp,
            f'{len(nums)} проекта' + ('' if okp else f'; заглавия {nums[:5]}…, дневник {trk[:5]}…'))

# ---------- КАРТИНКИ (OCR) ----------
tmp = tempfile.mkdtemp()
subprocess.run(['pdfimages', '-png', '-p', '-f', '5', '-l', str(N - 3), PDF, f'{tmp}/i'], check=True)
proj_at = {}; cur = 0
for i in range(1, N + 1):
    cur = max([k for k, v in proj_start.items() if v <= i], default=0)
    proj_at[i] = cur
# речник с българските думи от BG изданието: остатък от превода е истинска BG дума, а не шум от OCR
BGV = set()
if not M['cyr_ok'] and os.path.exists(os.environ.get('PREFLIGHT_BG_HTML', 'out/v3.html')):
    BGV = {w.lower() for w in re.findall(r'[А-Яа-я]{3,}', re.sub(r'<[^>]+>', ' ', open(os.environ.get('PREFLIGHT_BG_HTML', 'out/v3.html'), encoding='utf-8').read()))}
BGSTEM = re.compile(r'(дълж|шир|деб|проект|плоскост|рафт|страниц|дъно|капак|чекмедж|материал|размер|летв|напречн|детайл|изглед|разкрой|общо|конструкц|крак|врат|гръб)')
def tsv(f, lang):
    o = subprocess.run(['tesseract', f, '-', '-l', lang, '--psm', '11', 'tsv'], capture_output=True, text=True).stdout
    W = []
    for r in o.split('\n')[1:]:
        c = r.split('\t')
        if len(c) == 12 and c[11].strip(): W.append((int(c[6]), int(c[7]), int(c[8]), int(c[9]), float(c[10]), c[11].strip()))
    return W
def ocr(f):
    im = Image.open(f)
    if im.width < 300 or im.height < 200: return f, '', [], ''
    R = tsv(f, 'rus+eng'); cw = []
    if not M['cyr_ok']:
        E = tsv(f, os.environ.get('PREFLIGHT_LATIN_LANG', 'eng'))  # за езикови книги: eng+tur и т.н. (латиница с диакритики)
        for x, y, w, h, cf, t in R:
            core = re.sub(r'[^А-Яа-я]', '', t).lower()
            if len(core) < 4: continue
            if BGV and core not in BGV: continue
            # без BG речник (няма out/v3.html): броят се само истински български думи от плановете и таблиците,
            # иначе OCR чете латиницата като кирилица (KONSTRUKCIJA -> КОМ$УТВОКСИА) и дава фалшив НЕ МИНА
            if not BGV and not BGSTEM.search(core): continue
            # латински текст, прочетен грешно като кирилица: английският модел го чете уверено на същото място
            lat = [e for e in E if e[4] >= 70 and re.search(r'[A-Za-z\u00C0-\u024F]{3,}', e[5]) and
                   min(x + w, e[0] + e[2]) - max(x, e[0]) > 0.5 * w and min(y + h, e[1] + e[3]) - max(y, e[1]) > 0.5 * h]
            if not lat: cw.append(t)
    return f, ' '.join(t for *_, t in R), cw, ' '.join(t for *_, cf, t in [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in R] if cf >= 60)
with ThreadPoolExecutor(8) as ex: O = list(ex.map(ocr, sorted(glob.glob(f'{tmp}/i-*.png'))))
pnum_bad, cyr, eng = [], [], []
EN = {'the', 'and', 'with', 'side', 'front', 'back', 'shelf', 'board', 'panel', 'top', 'bottom', 'leg', 'legs', 'door',
      'drawer', 'cut', 'length', 'width', 'height', 'thickness', 'screw', 'glue', 'plywood', 'project', 'step'}
for f, t, cwo, tconf in O:
    pg = int(os.path.basename(f).split('-')[1])
    for n in re.findall(M['proj'] + r'\s*[·.:]?\s*(\d{1,2})\b', t.upper()):
        if proj_at[pg] and int(n) != proj_at[pg]: pnum_bad.append(f'стр.{pg}: {M["proj"]} {n} (трябва {proj_at[pg]})')
    # само думи с поне 2 букви, които нямат латински двойник (OCR чете латиница като кирилица: CUTIA -> СУПА)
    if cwo: cyr.append(f'стр.{pg}: „{cwo[0]}“')
    if L != 'en':
        w = [x for x in re.findall(r'[A-Za-z]{3,}', tconf) if x.lower() in EN]
        if w: eng.append(f'стр.{pg}: {",".join(sorted(set(w)))}')
rep('Картинки', f'„{M["proj"]} NN“ в картинките = номерът на проекта', not pnum_bad, '; '.join(sorted(set(pnum_bad))[:6]))
rep('Картинки', 'Няма английски думи в картинките', not eng, '; '.join(eng[:6]))
if not M['cyr_ok']:
    rep('Превод', 'Няма кирилица в текста', not re.search(r'[А-Яа-я]', ALL),
        ', '.join(sorted(set(re.findall(r'\S*[А-Яа-я]\S*', ALL)))[:8]))
    rep('Превод', 'Няма кирилица в картинките', not cyr, '; '.join(cyr[:6]))
if L == 'ro':  # 04.12.2026: румънски ș/ț със запетайка; ş/ţ със седила само в чужди (турски) думи, иначе шрифтът (locl ROM) ги смесва
    TRL = 'ıİğĞöÖüÜçÇ'
    bad_ro = sorted({w for w in re.findall(r'[^\W\d_]*[şţŞŢ][^\W\d_]*', ALL) if not re.search(f'[{TRL}]', w) and re.search('[ăâîĂÂÎșțȘȚ]', w)})
    bad_tr = sorted({w for w in re.findall(r'[^\W\d_]*[șȘ][^\W\d_]*', ALL) if re.search(f'[{TRL}]', w)})
    if HTMLF:  # в HTML: ş/ţ (седила) извън lang="tr" = грешка
        h2 = re.sub(r'<span lang="tr">.*?</span>', '', H, flags=re.S); h2 = re.sub(r'<[^>]+>', ' ', h2)
        bad_ro += sorted(set(re.findall(r'\S*[şţŞŢ]\S*', h2)))[:8]
    rep('Превод', 'RO: ș/ț със запетайка; турските думи със седила (ş)', not bad_ro and not bad_tr, ', '.join((bad_ro + bad_tr)[:10]))

# ---------- ПОСЛЕДНИ СТРАНИЦИ ----------
def qr(i):
    out = f'{tmp}/q{i}'
    subprocess.run(['pdftoppm', '-r', '300', '-gray', '-f', str(i), '-l', str(i), '-png', '-singlefile', PDF, out], check=True)
    img = cv2.imread(out + '.png', 0)
    d = cv2.QRCodeDetector()
    ok, vals, _, _ = d.detectAndDecodeMulti(img)
    vals = [v for v in (vals if ok else []) if v]
    if not vals:  # детекторът на OpenCV не хваща голям QR върху снимка при 300 dpi - пробва и по-малки мащаби (05.12.2026)
        for s in (0.5, 0.35, 0.25):
            v = d.detectAndDecode(cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA))[0]
            if v: vals = [v]; break
    return vals
END = (N - 1, N) if M['pages'] == 160 else (N - 2, N - 1)  # RS: бонус 159, реклама 160 = последна (Bran, 30.11.2026)
for i, name, need in ((END[0], 'Бонус', M['bonus']), (END[1], 'Реклама на курса', M['ad'])):
    v = qr(i); good = any(all(k in x for k in need) for x in v)
    rep('Последни стр.', f'{name} на стр. {i}: QR се сканира и води вярно', good, (v[0][:90] if v else 'няма прочетен QR'))
last = TX[N]
isbns = re.findall(r'97[89][-\d]{10,14}\d', last + TX[2] + TX[N - 1])
def isbn_ok(s):
    d = [int(c) for c in s if c.isdigit()]
    return len(d) == 13 and sum(x * (1 if k % 2 == 0 else 3) for k, x in enumerate(d)) % 10 == 0
if M['isbn']:
    rep('Последни стр.', f'ISBN = {M["isbn"]} и е валиден', M['isbn'] in isbns and isbn_ok(M['isbn']), ', '.join(isbns) or 'няма ISBN')
else:
    rep('Последни стр.', 'Без ISBN (за този пазар)', not isbns, ', '.join(isbns))

# ---------- ПРАЗНО МЯСТО И ТАБЛИЦИ (Щастливо куче BG, Bran 07.12.2026) ----------
# 1) Без „Моите бележки“ и линии за писане вместо съдържание в края на главите.
nb = [i for i in range(1, N + 1) if re.search(r'(?m)^\s*(Моите бележки|Бележки|Moje beleške|Notițele mele)\s*$', TX[i])]
rep('Празно', 'Няма „Моите бележки“ / линии за писане като пълнеж', not nb, ' '.join(f'стр.{i}' for i in nb))
# 2) Без почти празни страници: свободното отдолу е до 50% от наборното поле (стр. 4..N-3).
try:
    import fitz
    _d = fitz.open(PDF); emp = []
    for i in range(3, N - 3):
        pg = _d[i]; H0 = pg.rect.height; top, bot = 0.09 * H0, 0.90 * H0
        ys = [b[3] for b in pg.get_text('blocks') if b[3] < bot and not re.fullmatch(r'\s*\d{1,3}\s*', b[4])]
        ys += [im['bbox'][3] for im in pg.get_image_info()]
        low = max(ys) if ys else top
        free = (bot - low) / (bot - top)
        if free > 0.5: emp.append(f'стр.{i + 1} ({int(free * 100)}% празно)')
    rep('Празно', 'Няма почти празна страница (над 50% празно отдолу)', not emp, '; '.join(emp))
except Exception as e:
    rep('Празно', 'Няма почти празна страница (над 50% празно отдолу)', False, f'не може да се провери: {e}')
# 3) Таблиците нямат празни редове/клетки. Изключение: една таблица за попълване, чийто първи ред е попълнен пример
#    и празните редове са накрая.
if HTMLF:
    bad = []; fillt = 0
    for k, tb in enumerate(re.findall(r'<table[^>]*>(.*?)</table>', H, re.S), 1):
        rows = re.findall(r'<tr>(.*?)</tr>', tb, re.S)[1:]
        cells = [[re.sub(r'<(?!svg|span class="cb")[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)] for r in rows]
        emptyrow = [all(not c for c in r) for r in cells]
        part = [any(not c for c in r) and not all(not c for c in r) for r in cells]
        if not any(emptyrow) and not any(part): continue
        title = re.sub('<[^>]+>', '', (re.findall(r'<div class="h3">(.*?)</div>', H[:H.find(tb)], re.S) or [''])[-1]).strip()
        ok_fill = cells and not emptyrow[0] and not part[0] and not any(part) and emptyrow == sorted(emptyrow)
        if ok_fill and fillt == 0: fillt += 1; continue
        bad.append(f'„{title[:40]}“: {sum(emptyrow)} празни реда, {sum(part)} реда с празни клетки')
    rep('Празно', 'Таблиците нямат празни редове/клетки (освен 1 за попълване с примерен ред)', not bad, '; '.join(bad))

# ---------- ЗАГЛАВИЕ ----------
# Заглавието вътре = заглавието в офертата (фунията) на пазара (Bran, 30.11.2026). Подава се с PREFLIGHT_TITLE.
T = os.environ.get('PREFLIGHT_TITLE')
if T:
    rep('Заглавие', f'Стр. 1 = заглавието от офертата („{T}“)', NORM(T) in NORM(TX[1]), TX[1].strip().split('\n')[0][:60])
else:
    rep('Заглавие', 'Заглавието от офертата е подадено (PREFLIGHT_TITLE)', False, 'не е подадено - вземи го от офертата на пазара')

# ---------- ОТЧЕТ ----------
fails = [r for r in res if r[2] == 'НЕ МИНА']
print(f'ПРЕДПЕЧАТНА ПРОВЕРКА: {os.path.basename(PDF)} ({L.upper()}, {N} стр.)')
print('| Група | Правило | Резултат | Детайли |\n|---|---|---|---|')
for g, r_, s, d in res: print(f'| {g} | {r_} | {s} | {d} |')
print(f'\nОБЩО: {len(res) - len(fails)} от {len(res)} минават' + (f'; НЕ МИНАВАТ: {len(fails)}' if fails else ' - файлът е готов за преглед'))
sys.exit(1 if fails else 0)
