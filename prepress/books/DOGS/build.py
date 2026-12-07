"""Набор на „Щастливо куче, щастлив стопанин“ (BG) в WeasyPrint.
python3 build.py <pt> <lead>  -> out/v{SUF}.html, out/v{SUF}.pdf
Чете out/blocks.json (conv.py). Страници 160/161 са места за вмъкване (assemble.py).
Env: NOTES=N - брой страници „Бележки“ преди 160 (за точно 162); IMGW - ширина на картинките, мм."""
import re, sys, html, json, os
from weasyprint import HTML
from PIL import Image

FONT = float(sys.argv[1]); LEAD = float(sys.argv[2])
SUF = os.environ.get('SUF', '')
NOTES = int(os.environ.get('NOTES', '0'))
TITLE = 'Щастливо куче, щастлив стопанин'
SUB = 'Практическо ръководство за възпитание, обучение и изграждане на добри навици чрез системата L.E.A.S.H.'
ISBN = os.environ.get('ISBN', 'ISBN: [чака Националната библиотека]')
TW = 148 - float(os.environ.get('MO','11')) - float(os.environ.get('MI','16'))  # ширина на текста, мм
IMGW = float(os.environ.get('IMGW', str(TW)))
strip = lambda s: re.sub(r'<[^>]+>', '', s).strip()

B = json.load(open('out/blocks.json', encoding='utf-8'))
# v05 (Bran 07.12.2026): нови картинки в края на гл. 12 и 13 вместо „Моите бележки“; номерата след тях +1
def _cap(x): return {'t': 'Caption', 'x': f'<b>{x}</b>'}
for _b in B:
    if _b['t'] == 'Caption': _b['x'] = _b['x'].replace('Фиг. 63.', 'Фиг. 64.').replace('Фиг. 62.', 'Фиг. 63.')
_h1 = [k for k, _b in enumerate(B) if _b['t'] == 'Heading 1']
_i13 = next(k for k in _h1 if 'Глава 13' in B[k]['x']); _i14 = next(k for k in _h1 if 'Глава 14' in B[k]['x'])
B[_i14:_i14] = [{'t': 'img', 'name': 'image71'}, _cap('Фиг. 65. Редовният ветеринарен преглед е част от грижата за здравето.')]
B[_i13:_i13] = [{'t': 'img', 'name': 'image70'}, _cap('Фиг. 62. При възрастното куче обучението върви в неговото темпо.')]
# v05: в края на гл. 5 - обобщение на командите (Цел - дословно от точките 5.2-5.12)
_i5 = next(k for k in _h1 if 'Глава 5' in B[k]['x']); _i6 = next(k for k in _h1 if 'Глава 6' in B[k]['x'])
_rows = [[[{'t': 'Normal', 'x': '<b>Команда</b>'}], [{'t': 'Normal', 'x': '<b>Цел</b>'}]]]; _cmd = None
for _b in B[_i5:_i6]:
    _x = re.sub('<[^>]+>', '', _b.get('x', ''))
    if _b['t'] == 'Heading 2': _cmd = re.sub(r'^\d+\.\d+\.\s*', '', _x); _cmd = re.sub(r'^Команда\s+', '', _cmd)
    _m = re.match(r'\s*Цел:\s*(.*)', _x)
    if _m and _cmd: _rows.append([[{'t': 'Normal', 'x': _cmd}], [{'t': 'Normal', 'x': _m.group(1).strip()}]]); _cmd = None
B[_i6:_i6] = [{'t': 'Heading 3', 'x': '<b>Обобщение на командите</b>'}, {'t': 'table', 'rows': _rows}]

# ---------- поправки на текста ----------
FIX = [
    ('Фиг.1.', 'Фиг. 1.'),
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
def src_of(name):
    p = f'newimg/{name}.png'
    if os.path.exists(f'out/{p}'): return p, Image.open(f'out/{p}').size
    return f'img/{name}.png', Image.open(f'out/img/{name}.png').size
PHOTO = {f"image{n}" for n in (18, 19, 20, 21, 56, 61, 62, 63)}  # снимки без надписи - по-малки
PHW = float(os.environ.get('PHW', '88'))
FIT = json.load(open('out/figfit.json')) if os.path.exists('out/figfit.json') else {'h': {}, 'mv': {}}
FIT.setdefault('mv', {}); FIT.setdefault('h', {})
def fig(name, cap=None):
    src, (w, h) = src_of(name); r = w / h
    mw = PHW if name in PHOTO else IMGW; mh = mw / r
    if mh > 150: mh = 150; mw = mh * r
    if name in FIT['h']: mh = min(mh, FIT['h'][name]); mw = mh * r
    if name in FIT.get('big', {}): mh = FIT['big'][name]; mw = mh * r
    if mw > TW: mw = TW; mh = mw / r
    c = f'<div class="cap">{cap}</div>' if cap else ''
    return f'<div class="fig" id="F{name}"><img src="{src}" style="width:{mw:.2f}mm;height:{mh:.2f}mm">{c}</div>'

# ---------- иконки ----------
S = 'fill="none" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
T = 'fill="none" stroke="#000" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"'
IC = {
    'paw': f'<ellipse cx="12" cy="16" rx="4.6" ry="3.8" {S}/><circle cx="5.5" cy="10.5" r="1.9" {S}/><circle cx="9.3" cy="6" r="1.9" {S}/><circle cx="14.7" cy="6" r="1.9" {S}/><circle cx="18.5" cy="10.5" r="1.9" {S}/>',
    'error': f'<circle cx="12" cy="12" r="9" {S}/><path d="M9 9l6 6 M15 9l-6 6" {S}/>',
    'warn': f'<path d="M12 3l10 18H2z" {S}/><path d="M12 10v5 M12 18v.3" {S}/>',
    'shield': f'<path d="M12 2.5l8 3v6c0 5-3.5 8.5-8 10-4.5-1.5-8-5-8-10v-6z" {S}/><path d="M8.5 12l2.5 2.5 4.5-5" {S}/>',
    'check': f'<circle cx="10" cy="10" r="7" {S}/><path d="M15 15l6 6" {S}/><path d="M7 10.2l2 2 3.5-4" {S}/>',
    'target': f'<circle cx="12" cy="12" r="9" {S}/><circle cx="12" cy="12" r="5" {S}/><circle cx="12" cy="12" r="1.2" fill="#000"/>',
    'idea': f'<path d="M9 18h6 M10 21h4 M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z" {S}/>',
    'ball': f'<circle cx="12" cy="12" r="9" {S}/><path d="M4.5 7.5c4 1 7 4 8 12.5 M19.5 7.5c-4 1-7 4-8 12.5" {T}/>',
    'list': f'<rect x="4" y="4" width="16" height="18" rx="2" {S}/><path d="M9 2.5h6v3H9z" fill="#000"/><path d="M7.5 11l1.5 1.5 2.5-3 M7.5 17l1.5 1.5 2.5-3 M14 11h3 M14 17h3" {T}/>',
    'clock': f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 7v5l3 2" {S}/>',
    'heart': f'<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" {S}/>',
    'home': f'<path d="M3 11l9-7 9 7 M5.5 9.5V20h13V9.5" {S}/><path d="M10 20v-5h4v5" {S}/>',
    'steps': f'<path d="M2.5 21h5v-5h5v-5h5V6h4" {S}/><path d="M17 3l4 3-4 3" {S}/>',
    'leash': f'<circle cx="6" cy="18" r="3" {S}/><path d="M8.2 16C12 12 13 8 18 4 M15.5 3.5L19 3l.3 3.5" {S}/>',
    'bowl': f'<path d="M3 12h18c0 4.5-4 8-9 8s-9-3.5-9-8z" {S}/><path d="M8 9c0-1.5 1-2.5 2-3 M12 9c0-2 1-3 2-3.5" {T}/>',
    'question': f'<circle cx="12" cy="12" r="9" {S}/><path d="M9.3 9.5a2.8 2.8 0 1 1 3.9 2.6c-.8.4-1.2 1-1.2 1.9v.5 M12 17.5v.3" {S}/>',
    'bone': f'<path d="M7.5 9.5l7 7 M6.2 10.8a2.2 2.2 0 1 1-2.6-3.3 2.2 2.2 0 1 1 3.3-2.6 2.2 2.2 0 1 1 3.4 2.7l-1.6 1.6 M17.8 13.2a2.2 2.2 0 1 1 2.6 3.3 2.2 2.2 0 1 1-3.3 2.6 2.2 2.2 0 1 1-3.4-2.7l1.6-1.6" {S}/>',
    'table': f'<rect x="3" y="4" width="18" height="16" rx="1.5" {S}/><path d="M3 9h18 M3 14.5h18 M9.5 9v11" {T}/>',
    'ear': f'<path d="M6 10a6 6 0 1 1 10.5 4c-1.5 1.3-2.5 2.2-2.5 4a2.5 2.5 0 0 1-5 0" {S}/><path d="M10 10a2.5 2.5 0 0 1 5 0" {T}/>',
    'compass': f'<circle cx="12" cy="12" r="9" {S}/><path d="M15.5 8.5l-2 5-5 2 2-5z" {S}/>',
    'easy': f'<path d="M12 3v12 M7 10l5 5 5-5 M5 20h14" {S}/>',
}
ALT = {'paw': 'compass', 'error': 'warn', 'warn': 'shield', 'shield': 'warn', 'check': 'target', 'target': 'check',
       'idea': 'target', 'ball': 'bone', 'list': 'check', 'clock': 'steps', 'heart': 'paw', 'home': 'shield', 'steps': 'target',
       'leash': 'paw', 'bowl': 'heart', 'question': 'idea', 'bone': 'ball', 'table': 'list', 'ear': 'check', 'compass': 'paw', 'easy': 'idea'}
def ico(k, cls='hi'): return f'<svg viewBox="0 0 24 24" class="{cls}">{IC[k]}</svg>'
RULES = [
    (r'грешк', 'error'), (r'безопасн|риск|опасн|ухапване|инцидент|непосредствен', 'warn'), (r'предотвра|защит', 'shield'),
    (r'признац|сигнал|разпозна|ориентир|наблюд', 'check'), (r'упражнение', 'target'), (r'пример', 'idea'),
    (r'^игра|игри|играта|играчк', 'ball'), (r'подготов|правила|насоки|чеклист|проверка|потребности|условия', 'list'),
    (r'^кога|продължителн|режим', 'clock'), (r'грижа|доверие|радост|спокойств|комфорт', 'heart'), (r'дом|двор|ограда|място|зона', 'home'),
    (r'напредък|критери|успех|постепенно|започ|последователност|ниво|адаптация', 'steps'), (r'разходк|повод|ходене|излизане|метри|„до мен“', 'leash'),
    (r'хран|вода|купа|порци', 'bowl'), (r'зъби|козина|уши|нокт|разресване|докосване', 'paw'), (r'дъвч|гриз|копа', 'bone'),
    (r'запознаване|деца|кучета|котки|хора', 'paw'), (r'шум|лаене|лай', 'ear'),
]
def pick(t):
    tl = t.lower()
    for rx, k in RULES:
        if re.search(rx, tl): return k
    return 'paw'
def h3(t, k=None):
    return f'<div class="h3">{ico(k or pick(t))}<span>{html.escape(t)}</span></div>'

META = ['Цел', 'Необходими принадлежности', 'Необходими условия', 'Подходяща среда', 'Продължителност', 'Критерий за успех',
        'Следващо ниво', 'Кога да прекратиш']
MICON = {'Цел': 'target', 'Необходими принадлежности': 'bone', 'Необходими условия': 'list', 'Подходяща среда': 'home',
         'Продължителност': 'clock', 'Критерий за успех': 'check', 'Следващо ниво': 'steps', 'Кога да прекратиш': 'warn'}
def meta_of(x):
    m = re.match(r'\s*<b>\s*([^<:]+?)\s*:\s*</b>\s*(.*)$', x, re.S)
    if m and m.group(1) in META: return m.group(1), m.group(2)
    return None

# ---------- рендер ----------
tid = [0]; toc = []
def nid(): tid[0] += 1; return f't{tid[0]}'
BOLDLINE = lambda x: re.fullmatch(r'\s*<b>[^<]+</b>\s*', x or '')

# Таблици (Bran, 07.12.2026, v05): без празни редове и празни клетки (освен таблицата за проследяване в приложенията,
# която е за попълване и има примерен ред). Краят на главата се пълни с още редове СЪС СЪДЪРЖАНИЕ от POOL.
IC['ok'] = f'<circle cx="12" cy="12" r="9" {S}/><path d="M7.5 12.3l3 3 6-6.3" {S}/>'
IC['vet'] = f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 7v10 M7 12h10" {S}/>'
IC['stop'] = f'<path d="M8.3 3h7.4L21 8.3v7.4L15.7 21H8.3L3 15.7V8.3z" {S}/><path d="M9 9l6 6 M15 9l-6 6" {S}/>'
ROWS = {   # пълна замяна на редовете (с иконки)
    'Бърз ориентир за наблюдение': [
        ('{ok}Свободни движения, доброволен контакт', 'Остави избор за продължаване или почивка.'),
        ('{ok}Игрив поклон, махане с цялото тяло', 'Включи се в кратка игра и спри навреме.'),
        ('{warn}Облизване на устни, прозяване', 'Намали натиска и дай кратка почивка.'),
        ('{warn}Обръщане на глава, отдръпване', 'Спри приближаването и осигури пространство.'),
        ('{stop}Застиване, твърд поглед, ръмжене', 'Увеличи дистанцията; не докосвай и не наказвай.'),
        ('{stop}Настръхнала козина, видимо бяло на очите', 'Спри взаимодействието и дай пространство.'),
        ('{vet}Необичайна стойка или внезапна промяна', 'Потърси ветеринарна оценка.')],
}
FILL = {   # попълване на празните клетки в оригиналните редове: {ред: (колона, текст), ...}
    'Дневник за хигиенните навици': {1: [(2, 'Навън веднага - успех')], 2: [(2, 'Навън след 15 мин. - успех')],
        3: [(2, 'Инцидент вкъщи - почистено')], 4: [(0, '13:00'), (2, 'Навън веднага - успех')],
        5: [(0, '21:30'), (2, 'Навън - успех')]},
    'Дневник на епизодите на лаене': {3: [(0, 'Куриер на вратата'), (1, 'Силен лай и скачане'), (2, 'Награда за тишина на място')],
        4: [(0, 'Кучета навън, през прозореца'), (1, 'Лай и тичане'), (2, 'Фолио на долната част')]},
    'План на заниманията за седмицата': {1: [(2, 'Намери 6 хапки за 4 мин.')], 2: [(2, 'Докосва дланта 8 от 10 пъти')],
        3: [(2, 'Избра топката 3 пъти')], 4: [(2, 'Спокоен 10 мин. след това')], 5: [(2, 'Изпразни играчката за 6 мин.')],
        6: [(2, 'Намери ме зад вратата')], 7: [(2, 'Избра да почива в леглото')]},
    'Таблица за проследяване': {1: [(0, 'Ден 1, двор'), (1, 'Повикване от 5 м'), (2, '4 от 5 успешни; утре 8 м')]},
}
ADDROWS = {
    'Чеклист за подготовка на дома': [
        ('Място за тоалетна навън или подложки', '□'), ('Ензимен препарат за почистване на петна', '□'),
        ('Играчки за дъвчене според възрастта', '□'), ('Преграда за стълбите и опасните стаи', '□'),
        ('Телефон на ветеринар и спешна клиника', '□'), ('Чип, паспорт и регистрация', '□'),
        ('Спокоен кът за почивка', '□'), ('Подходяща храна за възрастта', '□')],
    'Проблем - възможна причина - първи стъпки': [
        ('Скачане върху хора', 'Търсене на внимание, възбуда', 'Награди четирите лапи на земята; не отговаряй на скачането.'),
        ('Хапане на ръце', 'Игра, смяна на зъбите', 'Подай играчка; прекъсни играта за кратко.'),
        ('Скимтене при раздяла', 'Тревога при самота', 'Кратки отсъствия; спокойно излизане и връщане.'),
        ('Не идва при повикване', 'Средата е по-интересна', 'Дълъг повод; награда при всяко идване.'),
        ('Пазене на храна и играчки', 'Страх от загуба на ресурс', 'Не взимай насила; размяна срещу награда.'),
        ('Страх от шумове', 'Фойерверки, гръмотевици', 'Безопасно място; постепенно привикване.'),
        ('Ядене от земята', 'Любопитство, глад', 'Команда „Пусни“; дълъг повод и наблюдение.'),
        ('Копаене в двора', 'Скука, жега, ловен инстинкт', 'Повече занимания; разрешено място за копаене.'),
        ('Бягство от двора', 'Скука, страх, разгонване', 'Провери оградата; повече разходки и игри.'),
        ('Нощно лаене в двора', 'Шумове, скука, самота', 'Повече занимания денем; място до дома.'),
        ('Неспокойство в колата', 'Липса на навик, гадене', 'Кратки пътувания; ветеринар при гадене.')],
}
POOL = {   # редове със съдържание за запълване на края на главата (FIT['rows'][заглавие] = колко от тях)
    'Чеклист за подготовка на дома': [(x, '□') for x in ('Нашийник с табелка и телефон', 'Торбички за изпражненията',
        'Лакомства за награди', 'Четка и нокторезачка', 'Колан или транспортна чанта за колата',
        'Хранителна играчка за самостоятелни занимания', 'Общи правила за цялото семейство', 'Проверена ограда на двора',
        'Покривало за дивана или леглото', 'Резерв за непредвидени ветеринарни разходи')],
    'Дневник за хигиенните навици': [('12:00', 'Разходка', 'Успех на тревата'), ('15:30', 'След дрямка', 'Навън веднага - успех'),
        ('18:00', 'Вечеря', 'Навън след 15 мин. - успех'), ('19:30', 'След игра', 'Навън - нямаше нужда'),
        ('23:00', 'Преди сън', 'Навън - успех'), ('03:00', 'Нощно събуждане', 'Навън, без игра - успех')],
    'Пример за запис на разходка': [('Тротоар с минувачи', '3 от 5 серии', 'Добави леко разсейване'),
        ('Паркинг сутрин', '4 от 5 серии', 'Добави една крачка'), ('Вечер, по тъмно', '2 от 5 серии', 'Кратки серии, повече награди'),
        ('Парк с кучета', '1 от 5 серии', 'Увеличи разстоянието')],
    'Дневник на епизодите на лаене': [('Телефонът звъни', 'Кратък лай', 'Без реакция; награда за тишина'),
        ('Сам вкъщи', 'Лай след 10 минути', 'Хранителна играчка преди излизане'),
        ('Гости в хола', 'Лай в първите минути', 'Спокоен кът с дъвчене'),
        ('Деца в съседния двор', 'Лай при викове', 'Игра в друга стая'),
        ('Котка по време на разходка', 'Лай и дърпане', 'Увеличи разстоянието'),
        ('Кола спира пред дома', 'Еднократен лай', 'Награда за спокойствие'),
        ('Асансьор и стъпки по стълбите', 'Ръмжене и лай', 'Бял шум и тиха зона'),
        ('Звънец по телевизията', 'Лай към вратата', 'Повторения на тих звук'),
        ('Пощальон пред оградата', 'Лай до оградата', 'Преграда и награда за връщане'),
        ('Велосипедист на разходка', 'Лай и подскачане', 'Повече разстояние и награда'),
        ('Шум от съседите', 'Лай и вслушване', 'Бял шум и спокойна игра')],
}
def tkey(r):   # хронология за дневника: нощните часове са в края на деня
    m = re.match(r'(\d\d):(\d\d)', r[0][0]['x'] if r[0] else '')
    return (int(m.group(1)) + (24 if int(m.group(1)) < 5 else 0)) * 60 + int(m.group(2)) if m else 0
def cellhtml(c):
    t = '<br>'.join(re.sub(r'□', '<span class="cb"></span>', x.get('x', '')) for x in c if 'x' in x)
    return re.sub(r'\{(ok|warn|stop|vet)\}', lambda m: ico(m.group(1), 'ti'), t)
def table(b, title=None):
    mk = lambda r: [[{'t': 'Normal', 'x': v}] for v in r]
    rows = [list(r) for r in b['rows']]; nc = len(rows[0])
    if title in ROWS: rows = rows[:1] + [mk(r) for r in ROWS[title]]
    for ri, cells in FILL.get(title, {}).items():
        for ci, v in cells: rows[ri][ci] = [{'t': 'Normal', 'x': v}]
    for r in ADDROWS.get(title, []): rows.append(mk(r))
    for r in POOL.get(title, [])[:FIT.get('rows', {}).get(title, 0)]: rows.append(mk(r))
    if title == 'Дневник за хигиенните навици': rows = rows[:1] + sorted(rows[1:], key=tkey)
    empty = sum(1 for r in rows[1:] for c in r if not cellhtml(c).strip())
    cls = 'tb' + (' log' if empty > len(rows) else '')
    hd = '<tr>' + ''.join(f'<th>{cellhtml(c)}</th>' for c in rows[0]) + '</tr>'
    bd = ''.join('<tr>' + ''.join(f'<td>{cellhtml(c)}</td>' for c in r) + '</tr>' for r in rows[1:])
    rh = FIT.get('rowh', {}).get(title)
    sty = f' style="--rh:{rh}mm"' if rh else ''
    if rh: cls += ' rh'
    return f'<table class="{cls} c{nc}"{sty}>{hd}{bd}</table>'

DAYM = re.compile(r'Време:\s*(.*?)\s*Критерий:\s*(.*?)\s*По-лесен вариант:\s*(.*)$', re.S)
def render(bl):
    out = []; i = 0
    while i < len(bl):
        b = bl[i]; t = b['t']; x = b.get('x', ''); s = strip(x)
        if t == 'img':
            cap = None
            if i + 1 < len(bl) and bl[i + 1]['t'] == 'Caption':
                cap = strip(bl[i + 1]['x']); i += 1
            out.append(fig(b['name'], cap)); i += 1; continue
        if t == 'table':
            ttl = next((strip(bl[k].get('x', '')) for k in range(i - 1, -1, -1) if bl[k]['t'].startswith('Heading')), None)
            out.append(table(b, ttl)); i += 1; continue
        if t == 'Caption': out.append(f'<div class="cap">{s}</div>'); i += 1; continue
        # списъци (Word) и ръчни „• “
        if 'li' in b or s.startswith('• '):
            dec = b.get('li') == 'decimal'; items = []; nid0 = b.get('nid')
            while i < len(bl) and ('li' in bl[i] or strip(bl[i].get('x', '')).startswith('• ')) and (bl[i].get('li') == 'decimal') == dec \
                    and (not dec or bl[i].get('nid') == nid0):
                items.append(re.sub(r'^\s*•\s*', '', bl[i]['x'])); i += 1
            if dec:
                out.append('<div class="ol">' + ''.join(f'<div class="oli"><span class="n">{k}</span><div>{v}</div></div>' for k, v in enumerate(items, 1)) + '</div>')
            else:
                out.append(''.join(f'<div class="bullet">{v}</div>' for v in items))
            continue
        long_ = len(s) > 90 or (s.endswith('.') and len(s) > 40)
        if t == 'Heading 2':
            if not s: i += 1; continue
            if long_: out.append(f'<div class="p">{x}</div>')
            elif s.endswith(':'): out.append(f'<div class="h4">{html.escape(s)}</div>')
            elif re.match(r'\d+\.\d+\.\s', s) or re.match(r'(Какво означава|Защо наказанието|Как да започнеш|Седмица \d|Ден 29|Чеклист за|Примерен дневен|Дневник за|Справочник|Финални насоки|Таблица за|Проблем -)', s):
                m = re.match(r'(\d+\.\d+)\.\s*(.*)$', s)
                a = nid()
                if m: out.append(f'<div class="h2" id="{a}"><span class="sn">{m.group(1)}</span><span>{html.escape(m.group(2))}</span></div>')
                else: out.append(f'<div class="h2" id="{a}"><span>{html.escape(s)}</span></div>')
            else: out.append(h3(s))
        elif t == 'Heading 3':
            if not s: i += 1; continue
            m = re.match(r'Ден (\d+)\.\s*(.*)$', s)
            if m:
                d, name = m.group(1), m.group(2)
                out.append(f'<div class="dh"><span class="dn">Ден {d}</span><span class="dt">{html.escape(name)}</span></div>')
            elif long_: out.append(f'<div class="p">{x}</div>')
            elif i + 1 < len(bl) and bl[i + 1]['t'] == 'table':
                out.append(f'<div class="kw">{h3(s, "table")}{table(bl[i + 1], s)}</div>'); i += 2; continue
            else: out.append(h3(s))
        elif t == 'Normal' and BOLDLINE(x) and len(s) < 100:
            if re.match(r'Игра \d+:', s):
                n, nm = re.match(r'Игра (\d+):\s*(.*)$', s).groups()
                out.append(f'<div class="game"><span class="gn">Игра {n}</span><span class="gt">{html.escape(nm)}</span></div>')
            elif s.startswith('Практическо упражнение'):
                nm = re.sub(r'^Практическо упражнение:?\s*', '', s)
                out.append(f'<div class="game ex"><span class="gn">{ico("target", "gi")}Упражнение</span><span class="gt">{html.escape(nm or "За промяна на навик")}</span></div>')
            elif re.match(r'Ден \d+ - ', s):
                out.append(f'<div class="h4">{html.escape(s)}</div>')
            elif s.endswith(':'): out.append(f'<div class="h4">{html.escape(s)}</div>')
            else: out.append(h3(s))
        elif t == 'Normal' and meta_of(x):
            grp = []
            while i < len(bl) and bl[i]['t'] == 'Normal' and 'li' not in bl[i] and meta_of(bl[i]['x']):
                grp.append(meta_of(bl[i]['x'])); i += 1
            out.append('<div class="meta">' + ''.join(f'<div class="mi">{ico(MICON[k], "mic")}<b>{k}:</b> {v}</div>' for k, v in grp) + '</div>')
            continue
        elif t == 'Normal' and DAYM.match(s):
            tm, kr, ez = DAYM.match(s).groups()
            out.append(f'<div class="meta day"><div class="mi">{ico("clock", "mic")}<b>Време:</b> {tm}</div>'
                       f'<div class="mi">{ico("check", "mic")}<b>Критерий:</b> {kr}</div><div class="mi">{ico("easy", "mic")}<b>По-лесен вариант:</b> {ez}</div></div>')
        else:
            out.append(f'<div class="p">{x}</div>')
        i += 1
    # картинка точно след заглавие -> след първия абзац текст (заглавие + картинка не се държат заедно)
    j = 1
    while j < len(out) - 1:
        if out[j].startswith('<div class="fig"') and re.match(r'<div class="(h2|h3|h4|dh|game)', out[j - 1]) and out[j + 1].startswith(('<div class="p"', '<div class="bullet"', '<div class="ol"')):
            out[j], out[j + 1] = out[j + 1], out[j]; j += 2; continue
        j += 1
    # преместване на картинка след k следващи блока (fit.py)
    for nm, kk in FIT['mv'].items():
        for j, l in enumerate(out):
            if f'id="F{nm}"' in l:
                el = out.pop(j); t = j
                for _ in range(abs(kk)):   # не минава през заглавие - картинката остава в своя раздел
                    if kk > 0 and t < len(out) and not re.match(r'<div class="(h2|h3|h4|dh|game)', out[t]): t += 1
                    if kk < 0 and t > 0 and not re.match(r'<div class="(h2|h3|h4|dh|game)', out[t - 1]): t -= 1
                out.insert(t, el); break
    # заглавие + следващия блок заедно
    res = []; k = 0
    HD = r'<div class="(h2|h3|h4|dh|game)'
    while k < len(out):
        l = out[k]
        if re.match(HD, l):
            grp = [l]; k += 1
            while k < len(out) and re.match(HD, out[k]): grp.append(out[k]); k += 1
            if k < len(out):
                nx = out[k]
                if nx.startswith('<div class="bullet">'):  # заглавие + първите 2 точки
                    bs = re.findall(r'<div class="bullet">.*?</div>(?=<div class="bullet">|$)', nx, re.S)
                    grp.append(''.join(bs[:2])); rest = ''.join(bs[2:])
                    res.append('<div class="kw">' + ''.join(grp) + '</div>'); k += 1
                    if rest: res.append(rest)
                    continue
                m = re.match(r'<div class="(meta[^"]*|ol)">(.*)</div>$', nx, re.S)
                if m:   # заглавие + първите 2 реда на карето / стъпките, останалото продължава отделно
                    cls, inner = m.groups(); it = 'mi' if cls.startswith('meta') else 'oli'
                    parts = re.split(f'(?=<div class="{it}">)', inner); parts = [x for x in parts if x]
                    if len(parts) > 3:
                        grp.append(f'<div class="{cls} top">' + ''.join(parts[:2]) + '</div>')
                        res.append('<div class="kw">' + ''.join(grp) + '</div>'); k += 1
                        res.append(f'<div class="{cls} cont">' + ''.join(parts[2:]) + '</div>'); continue
                grp.append(nx); k += 1
            res.append('<div class="kw">' + ''.join(grp) + '</div>'); continue
        res.append(l); k += 1
    return res

# ---------- разделяне на глави ----------
chap = []; front = []; cur = None; skip_toc = False
for b in B[2:]:
    s = strip(b.get('x', ''))
    if b['t'] == 'Heading 1':
        if s == 'Съдържание': skip_toc = True; continue
        skip_toc = False
        cur = {'h': s, 'b': []}; chap.append(cur); continue
    if skip_toc: continue
    if cur is None: front.append(b)
    else: cur['b'].append(b)

def notes_end(lab):
    n = FIT.get('notes', {}).get(lab, 0)
    if n < 3: return ''
    return '<div class="nend"><div class="nth">Моите бележки</div>' + '<div class="wl"></div>' * n + '</div>'
body = []
howto = None
for c in chap:
    h = c['h']
    if h == 'Как да използваш книгата': howto = c; continue
    m = re.match(r'Глава (\d+)\.\s*(.*)$', h)
    if m: lab, name = f'Глава {m.group(1)}', m.group(2); tl = f'Глава {m.group(1)} · {name}'
    elif h.startswith('Въведение'): lab, name = 'Въведение', h.split('. ', 1)[1]; tl = 'Въведение · ' + name
    else: lab, name = 'Приложения', h; tl = h
    a = nid(); toc.append((a, tl))
    items = render(c['b'])
    st = f' style="line-height:{FIT["chl"][lab]}"' if lab in FIT.get('chl', {}) else ''
    body.append(f'<section class="ch"{st}><div class="kw"><div class="chh" id="{a}"><div class="cl">{lab}</div><div class="ct">{html.escape(name)}</div></div>{items[0]}</div>'
                + '\n'.join(items[1:]) + notes_end(lab) + '</section>')

# ---------- две еднакви иконки подред (< 700 знака) ----------
def dedupe(H):
    SV = {k: f'<svg viewBox="0 0 24 24" class="hi">{v}</svg>' for k, v in IC.items()}
    inv = {v: k for k, v in SV.items()}
    parts = re.split(r'(<div class="h3"><svg[^>]*>.*?</svg>)', H)
    last = None; dist = 0
    for j, seg in enumerate(parts):
        if seg.startswith('<div class="h3"><svg'):
            k = inv.get(seg[len('<div class="h3">'):])
            if last is not None and k == last and dist < 700:
                nxt = None
                for seg2 in parts[j + 1:]:
                    if seg2.startswith('<div class="h3"><svg'): nxt = inv.get(seg2[len('<div class="h3">'):]); break
                for cand in [ALT.get(k, 'compass')] + list(IC):
                    if cand not in (last, nxt): k = cand; break
                parts[j] = '<div class="h3">' + SV[k]
            last = k; dist = 0
        else:
            dist += len(re.sub(r'<[^>]+>', '', seg))
    return ''.join(parts)

toc_html = ''.join(f'<li><a href="#{a}">{html.escape(l)}</a></li>' for a, l in toc)
warn = strip(front[0]['x']) if front else ''
howto_txt = ''.join(f'<div class="p">{b["x"]}</div>' for b in howto['b']) if howto else ''

css = f"""
@page {{ size: 148mm 210mm; bleed: 5mm; margin: {os.environ.get('MT','12')}mm 12mm {os.environ.get('MB','14')}mm 12mm; @bottom-center {{ content: counter(page); font: 8.5pt Inter; }} }}
@page :left {{ margin-left: {os.environ.get('MO','11')}mm; margin-right: {os.environ.get('MI','16')}mm; }} @page :right {{ margin-left: {os.environ.get('MI','16')}mm; margin-right: {os.environ.get('MO','11')}mm; }}
@page nonum {{ @bottom-center {{ content: none; }} }} @page full {{ margin: 0; @bottom-center {{ content: none; }} }}
html {{ font-family: Lora; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto; hyphenate-limit-chars: 6 3 3; hyphenate-character: "-"; }} body {{ margin: 0; }}
.p {{ margin: 0 0 .45em; orphans: 2; widows: 2; text-align: justify; }}
.kw {{ break-inside: avoid; }}
.bullet {{ position: relative; padding-left: 1.4em; margin: 0 0 .25em; break-inside: avoid; }}
.bullet::before {{ content: ''; position: absolute; left: .35em; top: .55em; width: .4em; height: .4em; background: #000; border-radius: 50%; }}
.ol {{ margin: 0 0 .45em; }} .oli {{ display: flex; gap: 2mm; margin: 0 0 .25em; break-inside: avoid; }}
.oli .n {{ flex: none; width: 1.45em; height: 1.45em; border-radius: 50%; background: #000; color: #fff; font: 700 .78em/1.86em Inter; text-align: center; margin-top: .1em; }}
.h2, .h3, .h4, .chh, .dh, .game {{ font-family: Inter; break-after: avoid; line-height: 1.2; hyphens: manual; }}
.h2 {{ display: flex; gap: 2.4mm; align-items: baseline; font-size: 1.22em; font-weight: 800; margin: 1.1em 0 .45em; padding-top: .4em; border-top: .8pt solid #000; }}
.h2 .sn {{ flex: none; font-size: .78em; background: #000; color: #fff; border-radius: 1.2mm; padding: .5mm 1.6mm; }}
.chh + .h2, .kw > .chh + .kw .h2 {{ border-top: none; }}
.h3 {{ display: flex; align-items: center; gap: 2mm; font-size: 1.02em; font-weight: 700; margin: .8em 0 .25em; }}
.h3 .hi {{ width: 5mm; height: 5mm; flex: none; }}
.h4 {{ font-size: .95em; font-weight: 700; margin: .6em 0 .2em; }}
.ch {{ break-before: {os.environ.get('CHBRK','auto')}; margin-top: 7mm; }} main > .ch:first-child {{ break-before: page; margin-top: 0; }}
.chh {{ padding-bottom: 3mm; border-bottom: 1.4pt solid #000; margin: 6mm 0 4mm; }}
.chh .cl {{ font: 700 9pt Inter; letter-spacing: .22em; text-transform: uppercase; margin-bottom: 2mm; }}
.chh .ct {{ font: 800 20pt/1.08 Inter; }}
.meta.top {{ border-radius: 1.6mm 1.6mm 0 0; padding-bottom: 0; margin-bottom: 0; }} .meta.cont {{ border-radius: 0 0 1.6mm 1.6mm; padding-top: 0; margin-top: 0; }} .ol.top {{ margin-bottom: 0; }}
.meta .mi {{ break-inside: avoid; }}
.meta {{ background: #ebebeb; border-radius: 1.6mm; padding: 2mm 3mm; margin: .35em 0 .6em; font-size: .93em; line-height: 1.3; }}
.meta .mi {{ position: relative; padding-left: 6.2mm; margin: .15em 0; }} .meta .mic {{ position: absolute; left: 0; top: .1em; width: 4.3mm; height: 4.3mm; }}
.meta b {{ font-family: Inter; font-size: .92em; }}
.dh {{ display: flex; align-items: baseline; gap: 2.5mm; margin: .95em 0 .3em; padding-top: .35em; border-top: .5pt solid #000; }}
.dh .dn {{ flex: none; font: 800 .8em Inter; background: #000; color: #fff; border-radius: 1mm; padding: .5mm 1.8mm; text-transform: uppercase; letter-spacing: .05em; }}
.dh .dt {{ font-weight: 800; font-size: 1.05em; }}
.game {{ display: flex; align-items: center; gap: 2.5mm; margin: 1em 0 .35em; border: 1pt solid #000; border-radius: 1.6mm; padding: 1.4mm 2.4mm; }}
.game .gn {{ flex: none; display: flex; align-items: center; gap: 1.2mm; font: 800 .78em Inter; background: #000; color: #fff; border-radius: 1mm; padding: .6mm 1.8mm; text-transform: uppercase; letter-spacing: .05em; }}
.game .gi {{ width: 3.6mm; height: 3.6mm; }} .game .gi * {{ stroke: #fff; }} .game .gi circle[fill] {{ fill: #fff; }}
.game .gt {{ font-weight: 800; font-size: 1.02em; }}
.fig {{ margin: .5em 0 .7em; break-inside: avoid; text-align: center; }} .fig img {{ display: inline-block; }}
.cap {{ font: italic .85em/1.3 Lora; text-align: center; margin-top: .25em; }}
.ti {{ width: 3.6mm; height: 3.6mm; vertical-align: -.7mm; margin-right: 1.6mm; }} .cb {{ display: inline-block; width: 3.4mm; height: 3.4mm; border: .9pt solid #000; vertical-align: -.5mm; }}
table {{ border-collapse: collapse; width: 100%; break-inside: avoid; font: 400 .86em/1.25 Inter; margin: .4em 0 .7em; }}
td, th {{ border: .5pt solid #000; padding: 1.2mm 1.8mm; text-align: left; vertical-align: top; }} th {{ background: #e6e6e6; font-weight: 700; }}
table.log td {{ height: 10mm; }} table.c3 td:first-child, table.c3 th:first-child {{ width: 24%; hyphens: manual; }}
.front {{ page: nonum; break-after: page; }}
.title {{ text-align: center; padding-top: 48mm; height: 150mm; position: relative; }}
.title .t {{ font: 800 27pt/1.12 Inter; text-transform: uppercase; hyphens: none; }} .title .s {{ font: 400 12pt/1.45 Lora; margin-top: 9mm; hyphens: none; }}
.title .pub {{ position: absolute; bottom: 0; width: 100%; font: 400 10pt Inter; }}
.imprint {{ font-size: 8pt; line-height: 1.4; padding-top: 70mm; }} .imprint .p {{ text-align: left; }}
.toc {{ page: nonum; }} .toc .sk {{ font: 800 20pt/1.05 Inter; padding-bottom: 3mm; border-bottom: 1.4pt solid #000; margin: 4mm 0 5mm; }}
.toc ul {{ list-style: none; padding: 0; margin: 0; font: 400 9pt/1.25 Inter; }} .toc li {{ margin: 0 0 2.3mm; }}
.toc a {{ color: #000; text-decoration: none; }} .toc a::after {{ content: leader('.') target-counter(attr(href), page); }}
.howto {{ margin-top: 8mm; border: 1pt solid #000; border-radius: 1.6mm; padding: 3mm 4mm; font-size: .95em; }} .howto .hh {{ font: 800 10pt Inter; margin-bottom: 1.5mm; }}
.nend {{ break-inside: avoid; margin-top: 5mm; }} .nend .nth {{ font: 800 11pt Inter; border-bottom: 1.2pt solid #000; padding-bottom: 1.5mm; }} table.rh td {{ height: var(--rh); }}
.notes {{ break-before: page; }} .notes .nt {{ font: 800 14pt Inter; border-bottom: 1.4pt solid #000; padding-bottom: 2mm; margin-bottom: 2mm; }} .wl {{ border-bottom: .5pt solid #000; height: 8.6mm; }}
.slot {{ page: full; break-before: page; height: 210mm; }}
.last {{ page: nonum; break-before: page; text-align: center; padding-top: 60mm; font: 400 9pt/1.5 Inter; }} .last .t {{ font-weight: 800; font-size: 12pt; text-transform: uppercase; }}
"""
front_html = f"""<section class="front title"><div class="t">Щастливо куче,<br>щастлив стопанин</div><div class="s">Практическо ръководство за възпитание,<br>обучение и изграждане на добри навици<br>чрез системата L.E.A.S.H.</div><div class="pub">Издателство Златен Ключ<br>София, 2026</div></section>
<section class="front imprint"><div class="p"><b>{TITLE.upper()}</b><br>{SUB}</div><div class="p">Първо издание</div>
<div class="p">{ISBN}<br>София, 2026</div><div class="p">{warn}</div>
<div class="p">Всички права запазени © Издателство Златен Ключ, 2026<br>Моля, не възпроизвеждай, не копирай и не разпространявай съдържанието на тази книга по какъвто и да е начин без изричното съгласие на издателството!</div></section>
<section class="toc"><div class="sk">Съдържание</div><ul>{toc_html}</ul><div class="howto"><div class="hh">Как да използваш книгата</div>{howto_txt}</div></section>"""
notes = ''.join('<section class="notes"><div class="nt">Бележки</div>' + '<div class="wl"></div>' * 19 + '</section>' for _ in range(NOTES))
back = notes + '<section class="slot" id="slot160"></section><section class="slot" id="slot161"></section>' + \
    f"""<section class="last"><div class="t">Щастливо куче,<br>щастлив стопанин</div><div>Практическо ръководство за възпитание, обучение<br>и изграждане на добри навици чрез системата L.E.A.S.H.</div><br><div>Първо издание</div><div>{ISBN}</div><div>София, 2026</div><br><div>Всички права запазени © Издателство Златен Ключ, 2026</div></section>"""
open(f'out/v{SUF}.html', 'w', encoding='utf-8').write(f'<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body>{front_html}<main>{dedupe("".join(body))}</main>{back}</body></html>')
doc = HTML(f'out/v{SUF}.html', base_url='out/').render(); doc.metadata.title = TITLE
doc.write_pdf(f'out/v{SUF}.pdf'); print('pages', len(doc.pages))
# отчет за fit.py: за всяка страница - долният край на съдържанието и първата картинка, ако страницата започва с нея
def leaves(b):
    ch = getattr(b, 'children', None)
    if type(b).__name__ in ('LineBox', 'InlineReplacedBox', 'BlockReplacedBox') or not ch:
        yield b; return
    for c in ch: yield from leaves(c)
rep = []
for pg in doc.pages:
    pb = pg._page_box; top = pb.content_box_y(); bot = top + pb.height
    ls = [l for c in pb.children if type(c).__name__ != 'MarginBox' for l in leaves(c) if getattr(l, 'height', 0) and l.height > 0]
    if not ls: rep.append({'gap': 1, 'first': None}); continue
    mx = max(l.position_y + l.height for l in ls); mn = min(ls, key=lambda l: l.position_y)
    first = None
    for c in pb.children:
        for b in [c] + list(getattr(c, 'children', [])):
            pass
    # първият блок с id F...
    def firstfig(b, depth=0):
        el = getattr(b, 'element', None)
        if el is not None and (el.get('id') or '').startswith('F') and abs(b.position_y - top) < 3:
            ih = [l.height for l in leaves(b) if type(l).__name__ in ('InlineReplacedBox', 'BlockReplacedBox')]
            return el.get('id')[1:], b.height, (ih[0] if ih else b.height)
        for c in getattr(b, 'children', []) or []:
            if getattr(c, 'position_y', 1e9) - top > 5: break
            r = firstfig(c, depth + 1)
            if r: return r
        return None
    ff = None
    for c in pb.children:
        if type(c).__name__ != 'MarginBox': ff = firstfig(c) or ff
    rep.append({'gap': (bot - mx) / pb.height, 'gap_px': bot - mx, 'first': ff, 'h': pb.height})
json.dump(rep, open(f'out/layout{SUF}.json', 'w'))
