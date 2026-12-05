"""Набор на „Тай чи на стол“ (BG) в WeasyPrint.
python3 build.py <pt> <lead>  -> out/v{SUF}.html, out/v{SUF}.pdf
Чете out/blocks.json (conv.py). Новите схеми (OpenAI) са в newimg/imageN.png и заместват старите по име.
Страници 160/161 са места за вмъкване (assemble.py)."""
import re, sys, html, json, os
from weasyprint import HTML
from PIL import Image

FONT = float(sys.argv[1]); LEAD = float(sys.argv[2])
SUF = os.environ.get('SUF', '')
TITLE = 'Тай чи на стол'
SUB = '28 дни по 10 минути за повече движение, гъвкавост и спокойствие у дома'
ISBN = os.environ.get('ISBN', 'ISBN: [чака Националната библиотека]')
TW = 115  # ширина на текста, мм
DAYIMG = float(os.environ.get('DAYIMG', '44'))   # ширина на картинката в блоковете на дните, мм
strip = lambda s: re.sub(r'<[^>]+>', '', s).strip()

B = json.load(open('out/blocks.json', encoding='utf-8'))

# ---------- поправки на текста (решения на Bran 04.12.2026) ----------
FIX = [
    # упр. 8: редът в текста = редът в картинката (надясно -> център -> наляво)
    ('Премести я плавно наляво, върни я в центъра и повтори надясно', 'Премести я плавно надясно, върни я в центъра и повтори наляво'),
    ('Премести топката наляво, върни я, после надясно.', 'Премести топката надясно, върни я, после наляво.'),
    ('Премести я малко наляво, като запазиш разстоянието между дланите. Върни я в центъра и повтори надясно.',
     'Премести я малко надясно, като запазиш разстоянието между дланите. Върни я в центъра и повтори наляво.'),
]
def fix(x):
    x = re.sub(r'“([^”“„]{1,80})”', r'„\1“', x).replace('–', '-').replace('—', '-')
    for a, b in FIX: x = x.replace(a, b)
    return x
def fixb(b):
    if 'x' in b: b['x'] = fix(b['x'])
    if b['t'] == 'table':
        for r in b['rows']:
            for c in r:
                for x in c: fixb(x)
for b in B: fixb(b)

# ---------- картинки ----------
NEWDIR = 'newimg'
def src_of(name):
    p = f'{NEWDIR}/{name}.png'
    if os.path.exists(f'out/{p}'): return p, Image.open(f'out/{p}').size
    im = Image.open(f'out/img/{name}.png'); return f'img/{name}.png', im.size

SCHEM = {f'image{n}' for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 15, 17, 18, 19, 20, 21, 22, 24, 27)}
def frames(name):  # 3 кадъра, ако оригиналната схема е широка (1140 px)
    return 3 if Image.open(f'out/img/{name}.png').width > 1000 else 2
def fig(name, kind='auto', cap=None):
    src, (w, h) = src_of(name)
    r = w / h
    if kind == 'day':   # еднаква височина на всички схеми в дните
        mh = float(os.environ.get('DAYH', '21.5')); mw = mh * r
        return f'<img src="{src}" style="width:{mw:.1f}mm;height:{mh:.1f}mm">'
    if name in SCHEM:
        mh = float(os.environ.get('H3', '34')) if frames(name) == 3 else float(os.environ.get('H2', '38'))
        mw = mh * r
    elif h > w:              # портрет (сутрешно движение 1)
        mh = 80; mw = mh * r
    else:                    # снимки и инфографики на цяла ширина
        mw = TW; mh = mw / r
        if mh > 150: mh = 150; mw = mh * r
    c = f'<div class="cap">{cap}</div>' if cap else ''
    return f'<div class="fig"><img src="{src}" style="width:{mw:.2f}mm;height:{mh:.2f}mm">{c}</div>'

# ---------- иконки ----------
S = 'fill="none" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
T = 'fill="none" stroke="#000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"'
IC = {
    # стол
    'chair': f'<path d="M7 3v10h10 M7 13v8 M17 13v8 M7 9h9" {S}/>',
    # плавна стрелка - движение
    'move': f'<path d="M3 15c3-6 7-8 11-8h6 M17 4l3 3-3 3" {S}/><path d="M4 20h7" {T}/>',
    # повторение: кръгови стрелки
    'repeat': f'<path d="M20 11a8 8 0 0 0-14-4.5L4 9 M4 4v5h5 M4 13a8 8 0 0 0 14 4.5l2-2.5 M20 20v-5h-5" {S}/>',
    'error': f'<circle cx="12" cy="12" r="9" {S}/><path d="M9 9l6 6 M15 9l-6 6" {S}/>',
    # по-лесно: стрелка надолу към линия
    'easy': f'<path d="M12 3v12 M7 10l5 5 5-5 M5 20h14" {S}/>',
    # опитай: длан
    'hand': f'<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V11 M11 10.5V4a1.5 1.5 0 0 1 3 0v6.5 M14 10.5V5.5a1.5 1.5 0 0 1 3 0V13 M17 11a1.5 1.5 0 0 1 3 0v3a7 7 0 0 1-7 7h-1a6 6 0 0 1-5-2.7L4.5 14.5a1.5 1.5 0 0 1 2.5-1.7L8 14" {S}/>',
    # провери: лупа с отметка
    'check': f'<circle cx="10" cy="10" r="7" {S}/><path d="M15 15l6 6" {S}/><path d="M7 10.2l2 2 3.5-4" {S}/>',
    'warn': f'<path d="M12 3l10 18H2z" {S}/><path d="M12 10v5 M12 18v.3" {S}/>',
    'steps': f'<path d="M2.5 21h5v-5h5v-5h5V6h4" {S}/><path d="M17 3l4 3-4 3" {S}/>',
    'idea': f'<path d="M9 18h6 M10 21h4 M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z" {S}/>',
    'list': f'<rect x="4" y="4" width="16" height="18" rx="2" {S}/><path d="M9 2.5h6v3H9z" fill="#000"/><path d="M7.5 11l1.5 1.5 2.5-3 M7.5 17l1.5 1.5 2.5-3 M14 11h3 M14 17h3" {T}/>',
    # дишане: вълни
    'breath': f'<path d="M3 9c2-2 4-2 6 0s4 2 6 0 4-2 6 0 M3 15c2-2 4-2 6 0s4 2 6 0 4-2 6 0" {S}/>',
    'question': f'<circle cx="12" cy="12" r="9" {S}/><path d="M9.3 9.5a2.8 2.8 0 1 1 3.9 2.6c-.8.4-1.2 1-1.2 1.9v.5 M12 17.5v.3" {S}/>',
    'target': f'<circle cx="12" cy="12" r="9" {S}/><circle cx="12" cy="12" r="5" {S}/><circle cx="12" cy="12" r="1.2" fill="#000"/>',
    'heart': f'<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" {S}/>',
    'clock': f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 7v5l3 2" {S}/>',
    'shield': f'<path d="M12 2.5l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10v-6z" {S}/><path d="M8.5 12l2.5 2.5 4.5-5" {S}/>',
    'compass': f'<circle cx="12" cy="12" r="9" {S}/><path d="M15.5 8.5l-2 5-5 2 2-5z" {S}/>',
}
H3ICON = {'опитай': 'hand', 'провери': 'check', 'начална позиция': 'chair', 'изпълнение': 'move', 'упражни движението': 'repeat',
          'честа грешка': 'error', 'по-лесен вариант': 'easy', 'контрол и адаптиране': 'target', 'последователност или адаптация': 'steps',
          'важно': 'warn', 'преди всяко занимание': 'list', 'основни правила': 'list', 'практически примери': 'idea',
          'основни принципи на плавния преход': 'steps', 'кратка практика за усвояване на плавните преходи': 'clock',
          'как да разбереш дали преходите са плавни?': 'question', 'моята цел': 'target', 'моят удобен час': 'clock',
          'какво ще запазя или променя?': 'question', 'кога е по-добре да пропуснеш заниманието': 'warn',
          'петминутна практика за дни с ниска енергия': 'clock'}
ALT = {'hand': 'idea', 'check': 'list', 'chair': 'shield', 'move': 'compass', 'repeat': 'clock', 'error': 'warn', 'easy': 'heart',
       'target': 'compass', 'steps': 'idea', 'warn': 'error', 'list': 'check', 'idea': 'hand', 'clock': 'repeat',
       'question': 'idea', 'shield': 'chair', 'compass': 'target', 'heart': 'easy', 'breath': 'heart'}
def ico(k, cls='hi'): return f'<svg viewBox="0 0 24 24" class="{cls}">{IC[k]}</svg>'
def pick(t):
    tl = t.lower().strip(' :')
    if tl in H3ICON: return H3ICON[tl]
    if 'дишане' in tl or 'дъх' in tl: return 'breath'
    if tl.startswith('при '): return 'heart'
    if tl.startswith('пример') or tl.startswith('от '): return 'idea'
    return 'compass'

# заглавия h3 с иконка; две еднакви иконки подред на < 700 знака -> втората се сменя (т. 6 на процеса)
_last = {'k': None, 'd': 0}
def h3(t, k=None):
    k = k or pick(t)
    if _last['k'] == k and _last['d'] < 700: k = ALT.get(k, 'compass')
    _last['k'] = k; _last['d'] = 0
    return f'<div class="h3">{ico(k)}<span>{html.escape(t)}</span></div>'
def txt(x):
    _last['d'] += len(strip(x)); return x

# ---------- разделяне на сегменти ----------
def is_marker(b):
    return b['t'] != 'img' and b['t'] != 'table' and re.match(r'ЧАСТ \d+ • ', strip(b['x']))
segs = []
front = []  # до ЧАСТ 1
for b in B:
    if is_marker(b):
        segs.append({'m': strip(b['x']), 'b': []}); continue
    if segs: segs[-1]['b'].append(b)
    else: front.append(b)

# ---------- рендер на блокове ----------
BOLDLINE = lambda x: re.fullmatch(r'\s*<b>[^<]+</b>\s*', x or '')
H2BOLD = {'Как да съчетаваш дишането с движенията - практически примери', '10-те най-чести грешки при тай чи на стол',
          'Как да преминаваш плавно от едно движение към друго', 'Как да адаптираш упражненията при различни физически ограничения',
          'Тай чи на стол в дни с умора и ниска енергия', 'Често задавани въпроси и отговори'}
tid = [0]; toc = []
def nid(): tid[0] += 1; return f't{tid[0]}'

def table(b):
    rows = b['rows']
    # блок от деня/сутринта: [картинка | текст]
    if len(rows) == 1 and len(rows[0]) == 2 and rows[0][0] and rows[0][0][0]['t'] == 'img':
        im = rows[0][0][0]; t = ' '.join(x['x'] for x in rows[0][1] if 'x' in x)
        return f'<div class="dblk">{fig(im["name"], "day")}<div class="dt">{txt(t)}</div></div>'
    cell = lambda c: '<br>'.join(re.sub(r'_{3,}\s*', '', re.sub(r'□', '<span class="cb"></span>', x.get('x', ''))).replace('\n', '<br>') for x in c)
    nc = len(rows[0])
    cls = 'cal' if nc == 8 else ('diary' if nc == 4 else 'tb')
    hd = '<tr>' + ''.join(f'<th>{cell(c)}</th>' for c in rows[0]) + '</tr>'
    bd = ''.join('<tr>' + ''.join(f'<td>{cell(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
    _last['d'] += 200
    return f'<table class="{cls}">{hd}{bd}</table>'

def render(bl, ctx=''):
    out = []; i = 0
    while i < len(bl):
        b = bl[i]; t = b['t']; x = b.get('x', ''); s = strip(x)
        if t == 'img':
            cap = None
            if i + 1 < len(bl) and bl[i + 1].get('x', '').startswith('Илюстрацията показва'):
                cap = bl[i + 1]['x']; i += 1
            out.append(fig(b['name'], cap=cap)); i += 1; continue
        if t == 'table': out.append(table(b)); i += 1; continue
        if s.startswith('Илюстрацията показва'): out.append(f'<div class="cap">{x}</div>'); i += 1; continue
        long_ = len(s) > 90 or (s.endswith('.') and len(s) > 40)
        if t == 'Heading 1' and not long_:
            if s == 'До края на десетте минути': out.append(f'<div class="half">{s}</div>')
            elif s == 'Контрол и адаптиране': out.append(h3(s))
            else:
                a = nid(); toc.append((a, 's', s)); _last['k'] = None
                np = ' np' if s.startswith(('Дневник', 'Моят 28-дневен', 'Моят план')) else ''
                if np:  # заглавие + увод + таблица на една страница
                    grp = [f'<div class="h2{np}" id="{a}">{html.escape(s)}</div>']; j = i + 1
                    while j < len(bl) and bl[j]['t'] != 'table': grp.append(f'<div class="p">{bl[j]["x"]}</div>'); j += 1
                    if j < len(bl): grp.append(table(bl[j]))
                    out.append('<div class="kwp">' + ''.join(grp) + '</div>'); i = j + 1; continue
                out.append(f'<div class="h2" id="{a}">{html.escape(s)}</div>')
        elif t == 'Heading 2' and not long_:
            m = re.match(r'(\d\d:\d\d-\d\d:\d\d)\s*\|\s*(.*)$', s)
            if m: out.append(f'<div class="tblk"><span class="tm">{m.group(1)}</span><span class="tn">{html.escape(m.group(2))}</span></div>')
            elif s == 'По-леко': out.append(f'<div class="box easy">{ico("easy", "bi")}<div><span class="bl">По-леко</span>{txt(bl[i+1]["x"])}</div></div>'); i += 1
            elif s == 'Насока за днес': out.append(f'<div class="hs">{ico("compass", "si")}Насока за днес</div>')
            elif i + 1 < len(bl) and re.fullmatch(r'[_\s]+', strip(bl[i + 1].get('x', '')) or 'x'):
                out.append(f'<div class="wq">{ico(pick(s), "hi")}<span>{html.escape(s)}</span></div>')
            else: out.append(h3(s))
        elif BOLDLINE(x) and len(s) < 110:
            if s in H2BOLD:
                a = nid(); toc.append((a, 's', s)); _last['k'] = None
                out.append(f'<div class="h2" id="{a}">{html.escape(s)}</div>')
            elif re.match(r'\d+\. ', s):    # въпрос от ЧЗВ
                out.append(f'<div class="h4 q">{html.escape(s)}</div>')
            elif s in ('ЗАКЛЮЧЕНИЕ', 'ПРЕДИ ДА ЗАПОЧНЕШ', 'СЪДЪРЖАНИЕ'): pass
            else: out.append(h3(s))
        elif '\n' in s and re.match(r'(<b>)?\d+\. ', x):   # „1. Използване на неподходящ стол\nИзбягвай…“
            head, body = x.split('\n', 1)
            m = re.match(r'(?:<b>)?(\d+)\.\s*(.*?)(?:</b>)?$', head)
            out.append(f'<div class="err"><span class="n">{m.group(1)}</span><div><b>{strip(m.group(2))}</b><br>{txt(body)}</div></div>')
        elif s.startswith('Самопроверка:'):
            out.append(f'<div class="box check">{ico("check", "bi")}<div><span class="bl">Самопроверка</span>{txt(x.split(":", 1)[1].strip())}</div></div>')
        elif re.match(r'(<b>)?Запомни:', x):
            out.append(f'<div class="box idea">{ico("idea", "bi")}<div><span class="bl">Запомни</span>{txt(re.sub(r"^(<b>)?Запомни:(</b>)?", "", x).strip())}</div></div>')
        elif s.startswith('Отбележи:'):
            out.append('<div class="mark">' + re.sub(r'□\s*', '<span class="cb"></span>', s.replace('Отбележи:', '<b>Отбележи:</b>')) + '</div>')
        elif s.startswith('Упражнения за справка:') or s.startswith('Подробно упражнение №'):
            out.append(f'<div class="ref">{x}</div>')
        elif s.startswith('Време:'):
            out.append(f'<div class="time">{ico("clock", "ti")}{s[6:].strip()}</div>')
        elif re.fullmatch(r'[_\s]+', s) or '____' in s:
            if re.fullmatch(r'[_\s]+', s):
                n = max(1, x.count('\n') + 1); out.append('<div class="wl"></div>' * n)
            else: out.append(f'<div class="p">{re.sub(r"_{4,}", "<span class=fl></span>", x)}</div>')
        else:
            # кратък ред, последван от още кратки редове след „:“ -> списък
            if out and (out[-1].endswith(':</div>') or out[-1].startswith('<div class="bullet"')) and len(s) < 140 and t == 'normal' \
                    and not re.match(r'(<b>)?[А-Я][^.]{2,40}\.(</b>)? ', x) and ctx != 'day':
                out.append(f'<div class="bullet">{txt(x)}</div>')
            elif re.match(r'<b>[^<]{3,60}[.:]</b>\s', x):
                out.append(f'<div class="bullet">{txt(x)}</div>')
            elif re.match(r'\d+ минута? - ', s) or re.match(r'(Понеделник|Сряда|Петък|В останалите|При [^:]{3,40}:|Ако [^:]{3,60}:)', s):
                out.append(f'<div class="bullet">{txt(x)}</div>')
            else: out.append(f'<div class="p">{txt(x)}</div>')
        i += 1
    # заглавие + следващия блок заедно
    res = []; k = 0
    while k < len(out):
        l = out[k]
        if re.match(r'<div class="(h2|h3|h4|hs|tblk|half|wq)', l):
            grp = [l]; k += 1
            while k < len(out) and re.match(r'<div class="(h2|h3|h4|hs|tblk|half|wq)', out[k]): grp.append(out[k]); k += 1
            if k < len(out): grp.append(out[k]); k += 1
            res.append('<div class="kw">' + ''.join(grp) + '</div>'); continue
        res.append(l); k += 1
    return res

# ---------- части ----------
PARTS = {1: ('Запознаване', 'какво е тай чи на стол'), 2: ('Подготовка', 'стол, стойка, дишане'), 3: ('S.E.A.T.', 'четирите принципа'),
         4: ('Упражненията', '20 движения стъпка по стъпка'), 5: ('Сутрешна рутина', '8 движения за 10 минути'),
         6: ('28 дни', 'ден по ден, по 10 минути'), 7: ('Практически приложения', 'кратки серии и адаптации'),
         8: ('Проследяване', 'календар, дневник, въпроси')}
PARTIMG = {3: 'image43', 5: 'image48'}   # обзорната картинка на частта стои на страницата на частта
def part(n):
    a = nid(); nm, sub = PARTS[n]; toc.append((a, 'part', f'Част {n} · {nm}'))
    if n in PARTIMG:
        src, (w, h) = src_of(PARTIMG[n]); r = w / h; mw = TW; mh = mw / r
        if mh > 120: mh = 120; mw = mh * r
        return (f'<section class="part pimg"><div class="pn" id="{a}">Част {n}</div>'
                f'<div class="pt">{nm}</div><div class="pe">{sub}</div><img src="{src}" style="width:{mw:.1f}mm;height:{mh:.1f}mm;margin-top:7mm"></section>')
    return (f'<section class="part"><div class="pn big" id="{a}">Част {n}</div>'
            f'<div class="pt">{nm}</div><div class="pe">{sub}</div></section>')

def ex_head(n, name, goal):
    a = nid(); toc.append((a, 'ex', f'{n}. {name}'))
    return (f'<div class="ph" id="P{n}"><div class="num">{n}</div><div class="phr"><div class="ek" id="{a}">УПРАЖНЕНИЕ</div>'
            f'<div class="et">{html.escape(name)}</div></div></div>' + (f'<div class="goal">{goal}</div>' if goal else ''))

WEEK = {1: 'Опора и основни жестове', 2: 'Редуване и съчетаване на ръцете', 3: 'Повече комбинации', 4: 'Самостоятелно свързване на движенията'}
body = []
# предна част: „Преди да започнеш“ (без ръкописното съдържание)
fr = []
for b in front:
    s = strip(b.get('x', ''))
    if s in ('СЪДЪРЖАНИЕ',): break
    fr.append(b)
fr = [b for b in fr if strip(b.get('x', '')) not in (TITLE, SUB, 'ПРЕДИ ДА ЗАПОЧНЕШ') and not (b['t'] == 'img' and b['name'] == 'image21' and fr.index(b) < 4)]
a = nid(); toc.append((a, 's', 'Преди да започнеш'))
body.append(f'<section class="sec"><div class="sk" id="{a}">Преди да започнеш</div>' + '\n'.join(render(fr[1:] if fr and fr[0]['t'] == 'img' else fr)) + '</section>')

cur = 0
for sg in segs:
    m = re.match(r'ЧАСТ (\d+) • (.*)$', sg['m']); n = int(m.group(1)); rest = m.group(2)
    if n != cur:
        cur = n; body.append(part(n))
    bl = [b for b in sg['b'] if not (b['t'] == 'img' and b['name'] in PARTIMG.values())]
    if n == 4:
        num = int(re.search(r'(\d+)$', rest).group(1))
        name = strip(bl[0]['x']); bl = bl[1:]
        goal = None
        if bl and bl[0]['t'] == 'normal' and len(strip(bl[0]['x'])) < 200 and 'Целта' in bl[0]['x'] and not BOLDLINE(bl[0]['x']):
            goal = bl[0]['x']; bl = bl[1:]
        elif bl and len(bl) > 1 and 'Целта' in bl[1].get('x', ''):
            goal = bl[0]['x'] + ' ' + bl[1]['x']; bl = bl[2:]
        head = ex_head(num, name, goal)   # първо заглавието: съдържанието трябва да е в реда на страниците
        items = render(bl)
        body.append(f'<section class="ex"><div class="kw">{head}{items[0]}</div>' + '\n'.join(items[1:]) + '</section>')
    elif n == 5:
        k = re.search(r'(\d)/8', rest).group(1); name = strip(bl[0]['x']); bl = bl[1:]
        a = nid(); toc.append((a, 'mv', f'Движение {k}/8 · {name}'))
        items = render(bl)
        # заглавие + времето + картинката заедно (иначе заглавието остава най-долу без картинката)
        nk = 2 if len(items) > 1 and items[0].startswith('<div class="time"') else 1
        body.append(f'<section class="mv"><div class="kw"><div class="mh" id="{a}"><span class="mk">{k}/8</span><span class="mt">{html.escape(name)}</span></div>{"".join(items[:nk])}</div>'
                    + '\n'.join(items[nk:]) + '</section>')
    elif n == 6:
        mm = re.search(r'СЕДМИЦА (\d) • ДЕН (\d+)', rest); w, d = int(mm.group(1)), int(mm.group(2))
        name = strip(bl[0]['x']); bl = bl[1:]
        a = nid(); toc.append((a, 'day', f'Ден {d} · {name}'))
        wk = f'<div class="wk">Седмица {w} · {WEEK[w]}</div>' if d in (1, 8, 15, 22) else ''
        intro = []
        while bl and bl[0]['t'] == 'normal': intro.append(bl.pop(0))
        items = render(bl, 'day')
        it = ''.join(f'<div class="{"dg" if k == 0 else "dp"}">{x["x"]}</div>' for k, x in enumerate(intro))
        # краят на деня (Насока + Отбележи + справка) заедно, без самотни редове на следващата страница
        for k, it2 in enumerate(items):
            if it2.startswith('<div class="kw"><div class="hs"'):
                items = items[:k] + ['<div class="dend">' + ''.join(items[k:]) + '</div>']; break
        body.append(f'<section class="day"><div class="kw">{wk}<div class="dh" id="{a}"><div class="dk">СЕДМИЦА {w} · ДЕН</div><div class="dn">{d:02d}</div>'
                    f'<div class="dtl">{html.escape(name)}</div></div>{it}</div>' + '\n'.join(items) + '</section>')  # заглавие + увод заедно
    else:
        items = render(bl)
        body.append('<section class="sp">' + '\n'.join(items) + '</section>')


# ---------- две еднакви иконки подред (същата мярка като preflight.py: < 700 знака текст между тях) ----------
def dedupe(H):
    SV = {k: f'<svg viewBox="0 0 24 24" class="hi">{v}</svg>' for k, v in IC.items()}
    inv = {v: k for k, v in SV.items()}
    parts = re.split(r'(<div class="h3"><svg[^>]*>.*?</svg>)', H)
    last = None; dist = 0
    for j, seg in enumerate(parts):
        if seg.startswith('<div class="h3"><svg'):
            svg = seg[len('<div class="h3">'):]; k = inv.get(svg)
            if last is not None and k == last and dist < 700:
                nk = ALT.get(k, 'compass')
                nxt = None
                for seg2 in parts[j + 1:]:
                    if seg2.startswith('<div class="h3"><svg'): nxt = inv.get(seg2[len('<div class="h3">'):]); break
                for cand in [nk] + list(IC):
                    if cand not in (last, nxt) and cand in SV: nk = cand; break
                parts[j] = '<div class="h3">' + SV[nk]; k = nk
            last = k; dist = 0
        else:
            dist += len(re.sub(r'<[^>]+>', '', seg))
    return ''.join(parts)

# ---------- съдържание ----------
def li(a, k, l): return f'<li class="t{k}"><a href="#{a}">{html.escape(l)}</a></li>'
tl = []; days = []
for a, k, l in toc:
    if k == 'day':
        days.append((a, l)); continue
    if days:  # дните на групи по седмица
        pass
    tl.append((a, k, l))
# дните: по един ред на седмица (първият ден на седмицата)
toc2 = []
KEEP_S = {'Преди да започнеш', 'Как да съчетаваш дишането с движенията - практически примери', '10-те най-чести грешки при тай чи на стол', 'Как да преминаваш плавно от едно движение към друго', 'Как да адаптираш упражненията при различни физически ограничения', 'Тай чи на стол в дни с умора и ниска енергия', 'Моят 28-дневен календар', 'Често задавани въпроси и отговори', 'Продължи със свое темпо', 'Сутрешно раздвижване за пет минути'}
for a, k, l in toc:
    if k == 'day':
        d = int(re.match(r'Ден (\d+)', l).group(1))
        if d in (1, 8, 15, 22): toc2.append((a, 'w', f'Седмица {(d - 1) // 7 + 1} · {WEEK[(d - 1) // 7 + 1]}'))
        continue
    if k == 'mv': continue
    if os.environ.get('TOCSHORT') == '1' and k == 's' and l not in KEEP_S: continue
    if k == 's' and toc2 and toc2[-1][1] in ('ex',) and False: continue
    toc2.append((a, k, l))
toc_html = ''.join(li(*x) for x in toc2)

css = f"""
@page {{ size: 148mm 210mm; bleed: 5mm; margin: 15mm 14mm 16mm 14mm; @bottom-center {{ content: counter(page); font: 9pt Inter; }} }}
@page :left {{ margin-left: 14mm; margin-right: 19mm; }} @page :right {{ margin-left: 19mm; margin-right: 14mm; }}
@page nonum {{ @bottom-center {{ content: none; }} }} @page full {{ margin: 0; @bottom-center {{ content: none; }} }}
html {{ font-family: Lora; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto; hyphenate-limit-chars: 6 3 3; }} body {{ margin: 0; }}
.p {{ margin: 0 0 .45em; orphans: 2; widows: 2; }}
.kw {{ break-inside: avoid; }} .kwp {{ break-inside: avoid; break-before: page; }} .kwp .h2 {{ border-top: none; margin-top: 0; padding-top: 0; }}
.bullet {{ position: relative; padding-left: 1.5em; margin: 0 0 .3em; break-inside: avoid; }} .bullet::before {{ content: ''; position: absolute; left: .35em; top: .55em; width: .42em; height: .42em; background: #000; }}
.h2, .h3, .h4, .sk, .hs, .tblk, .ph, .mh, .dh {{ font-family: Inter; break-after: avoid; line-height: 1.2; hyphens: manual; }}
.h2 {{ font-size: 1.28em; font-weight: 800; margin: 1.1em 0 .45em; padding-top: .35em; border-top: .8pt solid #000; }}
.sp > .kw:first-child .h2, .sp > .h2:first-child {{ border-top: none; margin-top: 0; padding-top: 0; }}
.h3 {{ display: flex; align-items: center; gap: 2mm; font-size: 1.02em; font-weight: 700; margin: .75em 0 .25em; }}
.h3 .hi {{ width: 5.2mm; height: 5.2mm; flex: none; }}
.h4 {{ font-size: 1em; font-weight: 700; margin: .7em 0 .2em; }}
.hs {{ display: flex; align-items: center; gap: 2mm; font-weight: 800; font-size: .95em; margin: .8em 0 .2em; letter-spacing: .02em; }} .hs .si {{ width: 5mm; height: 5mm; }}
.sec, .part {{ break-before: page; }} .ex {{ break-before: {'page' if os.environ.get('EXNP','1')=='1' else 'auto'}; margin-top: 9mm; }} .part + .ex {{ margin-top: 0; }} .day {{ margin-top: 9mm; }} .part + .day {{ margin-top: 0; }} .sp {{ break-before: page; }} .part + .sp {{ break-before: auto; }}
.sk {{ font: 800 22pt/1.05 Inter; padding-bottom: 3mm; border-bottom: 1.4pt solid #000; margin: 4mm 0 4mm; }}
.part {{ page: nonum; break-after: page; padding-top: 46mm; text-align: center; }}
.part.pimg {{ padding-top: 8mm; }} .part.pimg .pt {{ font-size: 22pt; }} .part .pn.big {{ font: 800 13pt Inter; letter-spacing: .3em; margin-bottom: 10mm; border-bottom: 1.4pt solid #000; display: inline-block; padding-bottom: 2mm; }} .part .pn {{ font: 700 11pt Inter; letter-spacing: .25em; text-transform: uppercase; }} .part .pl {{ font: 800 90pt/1 Inter; margin-top: 6mm; }}
.part .pt {{ font: 800 26pt/1.1 Inter; margin-top: 3mm; hyphens: none; }} .part .pe {{ font: 400 11.5pt Inter; letter-spacing: .1em; margin-top: 3mm; text-transform: uppercase; }}
.ph {{ display: flex; align-items: flex-end; gap: 3.5mm; padding-bottom: 3mm; border-bottom: 1.4pt solid #000; margin-bottom: 3mm; }}
.ph .num {{ font: 800 40pt/0.8 Inter; }} .ek {{ font: 700 8pt Inter; letter-spacing: .2em; margin-bottom: 1mm; }} .et {{ font: 800 16pt/1.12 Inter; }}
.goal {{ font-style: italic; margin: 0 0 .5em; }}
.mv {{ margin-top: 6mm; }} .part + .mv {{ margin-top: 0; }}
.mh {{ display: flex; align-items: center; gap: 3mm; border-bottom: 1pt solid #000; padding-bottom: 2mm; margin-bottom: 2mm; }}
.mk {{ font: 800 11pt Inter; background: #000; color: #fff; border-radius: 1.5mm; padding: .6mm 2mm; }} .mt {{ font: 800 14pt/1.15 Inter; }}
.time {{ display: flex; align-items: center; gap: 1.6mm; font: 600 .9em Inter; margin: 0 0 .3em; }} .time .ti {{ width: 4.2mm; height: 4.2mm; }}
.ref {{ font: 400 .85em Inter; margin: .3em 0 .5em; color: #000; }}
.dh {{ display: grid; grid-template-columns: auto 1fr; column-gap: 3.5mm; border-bottom: 1.4pt solid #000; padding-bottom: 2.5mm; margin-bottom: 2.5mm; }}
.dk {{ grid-column: 1 / 3; font: 700 8pt Inter; letter-spacing: .2em; margin-bottom: 1mm; }}
.dn {{ font: 800 34pt/0.85 Inter; }} .dtl {{ font: 800 15pt/1.12 Inter; align-self: end; }}
.wk {{ font: 800 10pt Inter; letter-spacing: .04em; text-transform: uppercase; background: #000; color: #fff; padding: 1.2mm 2.5mm; margin-bottom: 3mm; }} .dend {{ break-inside: avoid; }} .dg {{ font-weight: 700; margin: 0 0 .25em; }} .dp {{ font-size: .9em; margin: 0 0 .4em; }}
.tblk {{ display: flex; align-items: baseline; gap: 2.5mm; margin: .6em 0 .2em; border-top: .5pt solid #000; padding-top: .35em; }}
.tblk .tm {{ font: 700 .8em Inter; background: #000; color: #fff; padding: .4mm 1.6mm; border-radius: 1mm; white-space: nowrap; }} .tblk .tn {{ font-weight: 700; font-size: 1em; }}
.dblk img {{ max-width: 46mm; }} .dblk {{ display: flex; gap: 3.5mm; align-items: flex-start; break-inside: avoid; margin: 0 0 .3em; }} .dblk img {{ flex: none; }} .dblk .dt {{ font-size: {os.environ.get('DTF','.88')}em; line-height: 1.28; }}
.half {{ font: 700 .72em Inter; letter-spacing: .18em; text-transform: uppercase; text-align: center; margin: .5em 0 .1em; }}
.mark {{ font: 400 .9em Inter; margin: .4em 0 .2em; }} .mark b {{ margin-right: 1.5mm; }}
.cb {{ display: inline-block; width: 3.4mm; height: 3.4mm; border: .9pt solid #000; vertical-align: -.5mm; margin: 0 1.2mm 0 2.5mm; }}
.fig {{ margin: .5em 0 .7em; break-inside: avoid; text-align: center; }} .fig img {{ display: inline-block; }}
.cap {{ font: italic .85em Lora; text-align: center; margin-top: .2em; }}
.box {{ display: block; position: relative; margin: .5em 0 .6em; padding: 2.2mm 3mm 2.2mm 11mm; break-inside: avoid; }}
.box .bi {{ position: absolute; left: 3mm; top: 2.3mm; width: 5.4mm; height: 5.4mm; }} .box .bl {{ font: 800 .9em Inter; margin-right: .4em; }}
.box.check {{ background: #e9e9e9; border-radius: 1.6mm; }} .box.idea {{ border: 1pt solid #000; border-radius: 1.6mm; }} .box.easy {{ border-left: 2.2pt solid #000; }}
.err {{ display: block; position: relative; padding-left: 2.3em; margin: 0 0 .55em; break-inside: avoid; }}
.err .n {{ position: absolute; left: 0; top: .05em; width: 1.6em; height: 1.6em; border-radius: 50%; background: #000; color: #fff; font: 700 .8em/2em Inter; text-align: center; }}
.q {{ margin-top: .8em; }}
table {{ border-collapse: collapse; width: 100%; break-inside: avoid; font: 400 .88em/1.25 Inter; margin: .4em 0 .7em; }}
td, th {{ border: .5pt solid #000; padding: 1.2mm 1.8mm; text-align: left; vertical-align: top; }} th {{ background: #e6e6e6; font-weight: 700; hyphens: manual; }}
table.cal td, table.cal th {{ text-align: center; height: 11mm; vertical-align: middle; padding: .5mm; }} table.cal td:first-child, table.cal th:first-child {{ width: 13mm; }}
table.cal .cb {{ margin: 1mm 0 0; }}
table.diary td {{ height: 11mm; }} table.diary td:nth-child(4) {{ width: 52%; }}
.wq {{ display: flex; align-items: center; gap: 2mm; font: 700 1em Inter; margin: .75em 0 .1em; }} .wq .hi {{ width: 5.2mm; height: 5.2mm; }} .wl {{ border-bottom: .5pt solid #000; height: 8mm; }} .fl {{ display: inline-block; width: 40mm; border-bottom: .5pt solid #000; }}
.front {{ page: nonum; break-after: page; }}
.title {{ text-align: center; padding-top: 50mm; height: 122mm; position: relative; }}
.title .t {{ font: 800 30pt/1.1 Inter; text-transform: uppercase; hyphens: none; }} .title .s {{ font: 400 12.5pt/1.4 Lora; margin-top: 8mm; hyphens: none; }}
.title .pub {{ position: absolute; bottom: 0; width: 100%; font: 400 10pt Inter; }}
.imprint {{ font-size: 8pt; line-height: 1.4; padding-top: 85mm; }}
.toc {{ page: nonum; }} .toc .sk {{ font-size: 20pt; margin-top: 0; }}
.toc ul {{ list-style: none; padding: 0; margin: 0; font-size: {os.environ.get('TOCF','8.5')}pt; line-height: {os.environ.get('TOCL','1.15')}; }}
.toc li.tpart {{ font: 800 9pt Inter; letter-spacing: .06em; text-transform: uppercase; margin-top: .7em; }}
.toc li.ts, .toc li.tex, .toc li.tw {{ margin-left: 3mm; }} .toc a {{ color: #000; text-decoration: none; }}
.toc a::after {{ content: leader('.') target-counter(attr(href), page); }}
.slot {{ page: full; break-before: page; height: 210mm; }}
.last {{ page: nonum; break-before: page; text-align: center; padding-top: 60mm; font: 400 9pt/1.5 Inter; }} .last .t {{ font-weight: 800; font-size: 12pt; text-transform: uppercase; }}
"""
front_html = f"""<section class="front title"><div class="t">Тай чи<br>на стол</div><div class="s">28 дни по 10 минути -<br>за повече движение, гъвкавост<br>и спокойствие у дома</div><div class="pub">Издателство Златен Ключ<br>София, 2026</div></section>
<section class="front imprint"><div class="p"><b>{TITLE.upper()}</b><br>{SUB}</div><div class="p">Първо издание</div>
<div class="p">{ISBN}<br>София, 2026</div><div class="p">Книгата не замества консултация с лекар или физиотерапевт. При заболяване, скорошна операция, травма или проблем с равновесието обсъди програмата с медицински специалист преди началото.</div>
<div class="p">Всички права запазени © Издателство Златен Ключ, 2026<br>Моля, не възпроизвеждай, не копирай и не разпространявай съдържанието на тази книга по какъвто и да е начин без изричното съгласие на издателството!</div></section>
<section class="toc"><div class="sk">Съдържание</div><ul>{toc_html}</ul></section>"""
back = '<section class="slot" id="slot160"></section><section class="slot" id="slot161"></section>' + \
    f"""<section class="last"><div class="t">{TITLE}</div><div>28 дни по 10 минути -<br>за повече движение, гъвкавост и спокойствие у дома</div><br><div>Първо издание</div><div>{ISBN}</div><div>София, 2026</div><br><div>Всички права запазени © Издателство Златен Ключ, 2026</div></section>"""
open(f'out/v{SUF}.html', 'w', encoding='utf-8').write(f'<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body>{front_html}<main>{dedupe("".join(body))}</main>{back}</body></html>')
doc = HTML(f'out/v{SUF}.html', base_url='out/').render(); doc.metadata.title = TITLE
doc.write_pdf(f'out/v{SUF}.pdf'); print('pages', len(doc.pages))
