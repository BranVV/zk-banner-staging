"""Набор на книга с уроци (Компютърът без страх) в WeasyPrint.
python3 build_lessons.py <pt> <lead> [lesson_newpage 0/1]  -> out/v.html, out/v.pdf
Чете out/blocks.json (conv_lessons.py). Страници 160/161 са места за вмъкване (assemble)."""
import re, sys, html, json, os
from weasyprint import HTML

FONT = float(sys.argv[1]); LEAD = float(sys.argv[2]); NEWPAGE = int(sys.argv[3]) if len(sys.argv) > 3 else 1
IMGH = float(os.environ.get('IMGH', '92'))        # макс. височина на картинка, мм
TITLE = 'Компютърът без страх'
AUTHOR = 'Петър Илиев'
SUB = 'Научи се да работиш самостоятелно с компютъра чрез системата E.A.S.Y.'
ISBN = os.environ.get('ISBN', 'ISBN: [чака Националната библиотека]')
TW = 115  # ширина на текста, мм
strip = lambda s: re.sub(r'<[^>]+>', '', s).strip()

B = json.load(open('out/blocks.json', encoding='utf-8'))
for b in B:
    if 'x' in b: b['x'] = re.sub(r'“([^”“„]{1,40})”', r'„\1“', b['x']).replace('–', '-')

# --- иконки (черни, линейни)
S = 'fill="none" stroke="#000" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
IC = {
    'try': f'<path d="M4 20l1-4L16 5l3 3L8 19z M14 7l3 3" {S}/>',                                    # молив
    'warn': f'<path d="M12 3L2 20h20z" {S}/><path d="M12 9v5" {S}/><circle cx="12" cy="17" r=".6" fill="#000" stroke="#000"/>',
    'goal': f'<circle cx="12" cy="12" r="9" {S}/><circle cx="12" cy="12" r="5" {S}/><circle cx="12" cy="12" r="1.2" fill="#000"/>',
    'info': f'<circle cx="12" cy="12" r="9" {S}/><path d="M12 11v6" {S}/><circle cx="12" cy="7.5" r=".6" fill="#000" stroke="#000"/>',
    'go': f'<path d="M5 12h13 M13 6l6 6-6 6" {S}/>',
}
def ico(k, cls='bi'): return f'<svg viewBox="0 0 24 24" class="{cls}">{IC[k]}</svg>'
BOX = {'Опитай сам': ('try', 'Опитай сам'), 'Важно': ('warn', 'Важно'), 'Внимавай': ('warn', 'Внимавай'),
       'Първа цел': ('goal', 'Първа цел'), 'Проверка': ('info', 'Проверка'), 'Как се използват': ('info', 'Как се използват'),
       'Продължавай': ('go', 'Продължавай')}
LETTERS = {'E': ('Опознаваш', 'Explore'), 'A': ('Действаш', 'Act'), 'S': ('Пазиш се', 'Safe'), 'Y': ('Самостоятелност', 'Yourself')}

def box(x):
    m = re.match(r'(?:<b>)?\s*(Опитай сам|Важно|Внимавай|Първа цел|Проверка|Как се използват|Продължавай)\s*(?:</b>)?\s*(?:<b>)?\s*[-–:]\s*(?:</b>)?\s*(.*)$', x, re.S)
    if not m: return None
    k, lab = BOX[m.group(1)]
    return f'<div class="box {k}">{ico(k)}<div><span class="bl">{lab}</span>{m.group(2).strip()}</div></div>'

def img(b):
    w, h = b['w'], b['h']; mw = TW; mh = mw * h / w
    lim = 150 if h > w * 0.9 else IMGH
    if mh > lim: mh = lim; mw = mh * w / h
    cls = 'strip' if w / h > 3.2 else 'fig'
    if cls == 'strip':  # лентите със стъпки са само за ориентир - по-ниски
        mw = min(mw, TW); mh = mw * h / w
    return f'<div class="{cls}"><img src="{b["src"]}" style="width:{mw:.2f}mm;height:{mh:.2f}mm"></div>'

def step(x):
    m = re.match(r'<b>\s*(\d+)\.\s*</b>\s*(.*)$', x, re.S) or re.match(r'(\d+)\.\s+(.*)$', x, re.S)
    if m: return f'<div class="step"><span class="n">{m.group(1)}</span><div>{m.group(2)}</div></div>'
    return f'<div class="p">{x}</div>'

# --- разделяне на сегменти по LessonKicker
segs = []
for b in B:
    if b['t'] in ('Title', 'Subtitle'): continue
    if b['t'] == 'LessonKicker':
        k = re.sub(r'\s+', ' ', strip(b['x'])).strip(' •')
        m = re.match(r'([EASY]) · .*?/ УРОК (\d+)', k)
        if m and segs and segs[-1]['kind'] == 'lesson' and segs[-1]['num'] == int(m.group(2)):
            continue  # повторен етикет вътре в същия урок (урок 14: Wi-Fi)
        if m: segs.append({'kind': 'lesson', 'L': m.group(1), 'num': int(m.group(2)), 'b': []})
        else: segs.append({'kind': 'sec', 'name': k, 'b': []})
        continue
    if segs: segs[-1]['b'].append(b)
    elif b['t'] == 'img': EASY_IMG = b  # илюстрацията E.A.S.Y. от началото на ръкописа -> края на „Четири стъпки E.A.S.Y.“

tid = [0]; toc = []
def nid(): tid[0] += 1; return f't{tid[0]}'

def render_blocks(bl):
    out = []
    i = 0
    while i < len(bl):
        b = bl[i]; t = b['t']; x = b.get('x', '')
        if t == 'img': out.append(img(b))
        elif t == 'Heading 1': out.append(f'<div class="h2">{strip(x)}</div>')
        elif t == 'Heading 2': out.append(f'<div class="h3">{strip(x)}</div>')
        elif t in ('StepText',) and re.fullmatch(r'(<b>)?[^<]{3,40}:(</b>)?', x.strip()):
            out.append(f'<div class="h4">{strip(x)}</div>')
            j = i + 1
            while j < len(bl) and bl[j]['t'] == 'StepText' and not re.match(r'(<b>)?\s*\d+\.', bl[j]['x']) \
                    and not re.fullmatch(r'(<b>)?[^<]{3,40}:(</b>)?', bl[j]['x'].strip()) and len(strip(bl[j]['x'])) < 160 and not box(bl[j]['x']):
                out.append(f'<div class="bullet">{bl[j]["x"]}</div>'); j += 1
            i = j; continue
        elif t in ('StepText',):
            bx = box(x); out.append(bx if bx else step(x))
        elif t in ('Normal', 'List Paragraph', 'SmallText'):
            bx = box(x)
            if bx: out.append(bx)
            elif re.fullmatch(r'(\s*<b>[^<]*</b>\s*)+', x): out.append(f'<div class="h4">{strip(x)}</div>')
            elif re.match(r'<b>\d+\.\s', x):  # „1. Подготви устройството …“
                m = re.match(r'<b>(\d+)\.\s*([^<]*)</b>\s*(.*)$', x, re.S)
                out.append(f'<div class="step"><span class="n">{m.group(1)}</span><div><b>{m.group(2).strip()}.</b> {m.group(3)}</div></div>')
            else: out.append(f'<div class="p{" small" if t == "SmallText" else ""}">{x}</div>')
        elif t == 'NoteText':
            bx = box(x)
            if bx: out.append(bx)
            elif x.startswith('□'): out.append(f'<div class="chk"><span class="cb"></span>{x.lstrip("□ ").strip()}</div>')
            else:
                m = re.match(r'<b>([^<]+)</b>\s*(.*)$', x, re.S)
                out.append(f'<div class="dl"><b>{m.group(1).strip()}</b><div>{m.group(2)}</div></div>' if m else f'<div class="p">{x}</div>')
        elif t == 'TOCLine':
            m = re.match(r'<b>([^<]+)</b>\s*(.*)$', x, re.S)
            out.append(f'<div class="kb"><span class="key">{m.group(1).strip()}</span><div>{m.group(2)}</div></div>' if m else f'<div class="p">{x}</div>')
        else: out.append(f'<div class="p">{x}</div>')
        i += 1
    # заглавие + следващия блок заедно; картинка заедно с предходната стъпка
    res = []; k = 0
    while k < len(out):
        l = out[k]
        if re.match(r'<div class="h[234]"', l):
            grp = [l]; k += 1
            while k < len(out) and re.match(r'<div class="h[234]"', out[k]): grp.append(out[k]); k += 1
            if k < len(out): grp.append(out[k]); k += 1
            res.append('<div class="kw">' + ''.join(grp) + '</div>'); continue
        res.append(l); k += 1
    return res

def render_lesson(s):
    bl = s['b']
    # урокът: Heading 1 (първа тема), после SmallText (име на урока)
    i1 = next(i for i, b in enumerate(bl) if b['t'] == 'Heading 1')
    i2 = next(i for i, b in enumerate(bl) if b['t'] == 'SmallText')
    name = strip(bl[i2]['x']); rest = bl[:i2] + bl[i2 + 1:]
    a = nid(); toc.append((a, 'l', f'{s["num"]:02d}. {name}'))
    items = render_blocks(rest)
    head = (f'<div class="lh" id="{a}"><div class="lk">{s["L"]} · {LETTERS[s["L"]][0].upper()}</div>'
            f'<div class="ln"><span class="lnum">{s["num"]:02d}</span><span class="lt">{html.escape(name)}</span></div></div>')
    if len(items) >= 3:  # последните два блока на урока заедно - без самотно каре на нова страница (04.12.2026)
        items = items[:-2] + ['<div class="kw">' + items[-2] + items[-1] + '</div>']
    return f'<section class="lesson{" np" if NEWPAGE else ""}"><div class="kw">{head}{items[0]}</div>' + '\n'.join(items[1:]) + '</section>'

def render_sec(s, name=None):
    name = name or s['name'].capitalize()
    a = nid(); toc.append((a, 's', name))
    bl = s['b']
    if bl and bl[0]['t'] == 'Heading 1': sub = strip(bl[0]['x']); bl = bl[1:]
    else: sub = None
    items = render_blocks(bl)
    return (f'<section class="sec"><div class="kw"><div class="sk" id="{a}">{html.escape(name)}</div>'
            + (f'<div class="st">{html.escape(sub)}</div>' if sub else '') + (items[0] if items else '') + '</div>' + '\n'.join(items[1:]) + '</section>')

def part(letter, num):
    a = nid(); nm, en = LETTERS[letter]; toc.append((a, 'part', f'Част {num} - {letter} · {nm}'))
    return (f'<section class="part"><div class="pn" id="{a}">Част {num}</div><div class="pl">{letter}</div>'
            f'<div class="pt">{nm}</div><div class="pe">{en}</div></section>')

out = []
front_secs = [s for s in segs if s['kind'] == 'sec' and s['name'] in ('ВЪВЕДЕНИЕ', 'КАК ДА ИЗПОЛЗВАШ КНИГАТА')]
for s in front_secs:
    if s['name'] == 'КАК ДА ИЗПОЛЗВАШ КНИГАТА': s['b'].append(EASY_IMG)
for s in front_secs:
    out.append(render_sec(s, {'ВЪВЕДЕНИЕ': 'Въведение', 'КАК ДА ИЗПОЛЗВАШ КНИГАТА': 'Как да използваш книгата'}[s['name']]))
cur = None; pn = 0
for s in segs:
    if s['kind'] != 'lesson': continue
    if s['L'] != cur:
        cur = s['L']; pn += 1; out.append(part(cur, pn))
    out.append(render_lesson(s))
# справочник
a = nid(); toc.append((a, 'part', 'Справочник'))
out.append(f'<section class="part"><div class="pn" id="{a}">Справочник</div><div class="pt">Под ръка</div><div class="pe">клавиши · бързи решения · речник</div></section>')
refs = [s for s in segs if s['kind'] == 'sec' and s['name'] not in ('ВЪВЕДЕНИЕ', 'КАК ДА ИЗПОЛЗВАШ КНИГАТА', 'СЪДЪРЖАНИЕ')]
NAMES = {'СПРАВОЧНИ МАТЕРИАЛИ': 'Клавишни комбинации', 'БЪРЗИ РЕШЕНИЯ': 'Бързи решения', 'РЕЧНИК': 'Речник', 'ЗАКЛЮЧЕНИЕ': 'Заключение'}
merged = []
for s in refs:  # двата блока „Справочни материали“ и „Бързи решения“ се събират в по един раздел
    if merged and merged[-1]['name'] == s['name']: merged[-1]['b'] += s['b']
    else: merged.append({'kind': 'sec', 'name': s['name'], 'b': list(s['b'])})
for s in merged:
    s2 = dict(s); s2['b'] = [({'t': 'Heading 2', 'x': b['x']} if b['t'] == 'Heading 1' and k > 0 else b) for k, b in enumerate(s['b'])]
    if s2['b'] and s2['b'][0]['t'] == 'Heading 1': s2['b'][0] = {'t': 'Heading 2', 'x': s2['b'][0]['x']}
    for b in s2['b']:  # „Клавишни комбинации: основни“ под заглавие „Клавишни комбинации“ -> „Основни“
        if b['t'] == 'Heading 2' and b['x'].startswith('Клавишни комбинации: '): b['x'] = b['x'].split(': ', 1)[1].capitalize()
    out.append(render_sec(s2, NAMES.get(s['name'], s['name'].capitalize())).replace('<section class="sec">', '<section class="sec ref">', 1))
body = '\n'.join(out)

def li(a, k, l): return f'<li class="t{k}{" brk" if l.startswith("Част 4") else ""}"><a href="#{a}">{html.escape(l)}</a></li>'
toc_html = ''.join(li(*x) for x in toc)
lessons = [x for x in toc if x[1] == 'l']

css = f"""
@page {{ size: 148mm 210mm; bleed: 5mm; margin: 15mm 14mm 16mm 14mm; @bottom-center {{ content: counter(page); font: 9pt Inter; }} }}
@page :left {{ margin-left: 14mm; margin-right: 19mm; }} @page :right {{ margin-left: 19mm; margin-right: 14mm; }}
@page nonum {{ @bottom-center {{ content: none; }} }} @page full {{ margin: 0; @bottom-center {{ content: none; }} }}
html {{ font-family: Lora; font-size: {FONT}pt; line-height: {LEAD}; color: #000; hyphens: auto; hyphenate-limit-chars: 6 3 3; }} body {{ margin: 0; }}
.p {{ margin: 0 0 .45em; text-align: left; orphans: 2; widows: 2; }} .p.small {{ font-size: .92em; }}
.kw {{ break-inside: avoid; }}
.bullet {{ position: relative; padding-left: 2.15em; margin: 0 0 .3em; break-inside: avoid; }} .bullet::before {{ content: ''; position: absolute; left: .5em; top: .55em; width: .42em; height: .42em; background: #000; }}
.h2, .h3, .h4, .lh, .sk, .st {{ font-family: Inter; break-after: avoid; line-height: 1.2; hyphens: manual; }}
.h2 {{ font-size: 1.22em; font-weight: 800; margin: 1.15em 0 .45em; padding-top: .35em; border-top: .8pt solid #000; }}
.h3 {{ font-size: 1.05em; font-weight: 700; margin: .8em 0 .25em; }} .h4 {{ font-size: 1em; font-weight: 700; margin: .7em 0 .25em; }}
.lesson {{ margin-top: 8mm; }} .lesson.np, .sec, .part {{ break-before: page; }} .part + .lesson {{ margin-top: 0; }}
.lesson.np {{ margin-top: 0; }}
.lh {{ margin: 0 0 4mm; padding-bottom: 3mm; border-bottom: 1.4pt solid #000; }}
.lk {{ font: 700 8.5pt Inter; letter-spacing: .18em; margin-bottom: 1.5mm; }}
.ln {{ display: flex; align-items: flex-end; gap: 3.5mm; }} .lnum {{ font: 800 34pt/0.8 Inter; }} .lt {{ font: 800 15.5pt/1.12 Inter; }}
.lh + .h2, .kw > .lh + .h2 {{ border-top: none; padding-top: 0; margin-top: .3em; }}
.sk {{ font: 800 24pt/1.05 Inter; padding-bottom: 3mm; border-bottom: 1.4pt solid #000; margin: 4mm 0 3mm; }}
.st {{ font: 700 1.15em Inter; margin: 0 0 .5em; }}
.part {{ page: nonum; break-after: page; padding-top: 48mm; text-align: center; }}
.part .pn {{ font: 700 11pt Inter; letter-spacing: .25em; text-transform: uppercase; }} .part .pl {{ font: 800 96pt/1 Inter; margin-top: 6mm; }}
.part .pt {{ font: 800 28pt/1.1 Inter; margin-top: 3mm; }} .part .pe {{ font: 400 12pt Inter; letter-spacing: .12em; margin-top: 3mm; text-transform: uppercase; }}
.step {{ display: block; position: relative; padding-left: 2.15em; margin: 0 0 .4em; break-inside: avoid; }}
.step .n {{ position: absolute; left: 0; top: .02em; width: 1.55em; height: 1.55em; border-radius: 50%; background: #000; color: #fff; font: 700 .82em/1.9em Inter; text-align: center; margin-top: -.05em; }}
.fig, .strip {{ margin: .55em 0 .7em; break-inside: avoid; text-align: center; }} .fig img, .strip img {{ display: inline-block; }}
.box {{ display: block; position: relative; margin: .5em 0 .6em; padding: 2.2mm 3mm 2.2mm 11mm; break-inside: avoid; page-break-inside: avoid; }}
.box .bi {{ position: absolute; left: 3mm; top: 2.3mm; width: 5.6mm; height: 5.6mm; }} .box .bl {{ font: 800 .9em Inter; margin-right: .4em; }}
.box.try, .box.goal {{ background: #e9e9e9; border-radius: 1.6mm; }}
.box.warn {{ border: 1pt solid #000; border-radius: 1.6mm; }} .box.info, .box.go {{ border-left: 2.2pt solid #000; }}
.kb {{ display: block; position: relative; padding: 1.3mm 0 1.3mm 34mm; border-bottom: .4pt solid #888; break-inside: avoid; }}
.kb .key {{ position: absolute; left: 0; top: 1.5mm; width: 32mm; font: 700 .9em Inter; }}
.dl {{ padding: .9mm 0; border-bottom: .4pt solid #888; break-inside: avoid; line-height: 1.25; }} .dl b {{ font-family: Inter; }}
.chk {{ display: block; position: relative; padding-left: 8mm; margin: 0 0 .5em; break-inside: avoid; }} .chk .cb {{ position: absolute; left: 0; top: .15em; width: 4.2mm; height: 4.2mm; border: 1pt solid #000; }}
.front {{ page: nonum; break-after: page; }}
.title {{ text-align: center; padding-top: 55mm; height: 137mm; position: relative; }}
.title .au {{ font: 600 12pt Inter; letter-spacing: .08em; margin-bottom: 8mm; }} .title .t {{ font: 800 25pt/1.15 Inter; text-transform: uppercase; hyphens: none; }} .title .s {{ font: 400 12pt/1.4 Lora; margin-top: 7mm; hyphens: none; }}
.title .pub {{ position: absolute; bottom: 0; width: 100%; font: 400 10pt Inter; }}
.imprint {{ font-size: 8pt; line-height: 1.4; padding-top: 68mm; }} .imprint .p {{ text-align: left; }}
.toc {{ page: nonum; }} .toc .sk {{ font-size: 20pt; margin-top: 0; }}
.toc ul {{ list-style: none; padding: 0; margin: 0; font-size: 9.6pt; line-height: {os.environ.get('TOCLH','1.27')}; }} .toc li.brk {{ break-before: page; margin-top: 0; }}
.toc li.tpart {{ font: 800 9pt Inter; letter-spacing: .06em; text-transform: uppercase; margin-top: .75em; }} .toc li.ts {{ font-weight: 600; margin-top: .3em; }}
.toc li.tl {{ margin-left: 3mm; }} .toc a {{ color: #000; text-decoration: none; }}
.toc a::after {{ content: leader('.') target-counter(attr(href), page); }}
.back {{ break-before: page; }}
table.trk {{ border-collapse: collapse; width: 100%; hyphens: none; font: 400 8pt/1.05 Inter; }} table.trk td, table.trk th {{ border: .35pt solid #000; padding: .2pt 2.5pt; height: 3.65mm; text-align: left; }}
table.trk th {{ background: #e6e6e6; }} table.trk.mid {{ font: 400 8.2pt/1.05 Inter; }} table.trk.mid td {{ height: 3.75mm; vertical-align: middle; }} table.trk.big {{ font: 400 9pt/1.15 Inter; }} table.trk.big td {{ height: 6.4mm; padding: .5pt 3pt; vertical-align: middle; }} table.trk td:nth-child(1) {{ width: 7mm; }} table.trk td:nth-child(3), table.trk td:nth-child(4) {{ width: 14mm; }}
.slot {{ page: full; break-before: page; height: 210mm; }}
.last {{ page: nonum; break-before: page; text-align: center; padding-top: 55mm; font: 400 9pt/1.5 Inter; }} .last .t {{ font-weight: 800; font-size: 11.5pt; text-transform: uppercase; }}
"""
TM = ('Търговските марки, уебсайтовете, наименованията на продукти и услуги, както и всяка друга интелектуална собственост, която е включена в изображение, '
      'използвано в тази книга, принадлежи на съответните компании и е защитена от международното авторско право. Изображенията са използвани с цел даване '
      'на конкретни примери от практиката и не следва да се тълкуват като препоръка или одобрение към книгата от страна на съответната компания.')
front = f"""<section class="front title"><div class="t">{TITLE.replace(" без ", "<br>без ")}</div><div class="s">{SUB.replace(" чрез ", "<br>чрез ")}</div><div class="pub">Издателство Златен Ключ<br>София, 2026</div></section>
<section class="front imprint"><div class="p">{TM}</div><div class="p"><b>{TITLE.upper()}</b><br>{SUB}</div><div class="p">Първо издание</div>
<div class="p">{ISBN}<br>София, 2026</div><div class="p">Всички права запазени © Издателство Златен Ключ, 2026<br>Моля, не възпроизвеждай, не копирай и не разпространявай
съдържанието на тази книга по какъвто и да е начин без изричното съгласие на издателството!</div></section>
<section class="toc"><div class="sk">Съдържание</div><ul>{toc_html}</ul></section>"""
TRACK2 = os.environ.get('TRACK2') == '1'   # дневникът на 2 страници (по-високи редове) - донагласяне до 162 (т. 3 на процеса)
def _trk(rows, cont=False):
    head = ('<div class="sk" style="font-size:18pt;margin-top:0">Моят напредък</div>'
            '<div class="p small">Отбелязвай всеки урок, който можеш да изпълниш сам, без да гледаш в книгата.</div>') if not cont else \
           '<div class="sk" style="font-size:18pt;margin-top:0">Моят напредък</div>'
    return (f'<section class="back">{head}<table class="trk{" big" if TRACK2 else ""}"><thead><tr><th>№</th><th>Урок</th><th>Дата</th><th>Мога ✓</th></tr></thead><tbody>'
            + ''.join(f'<tr><td>{l.split(".")[0]}</td><td>{html.escape(l.split(". ", 1)[1])}</td><td></td><td></td></tr>' for _, _, l in rows)
            + '</tbody></table></section>')
if TRACK2:
    half = 21  # части E и A (уроци 1-21) / части S и Y (22-38)
    tracker = _trk(lessons[:half]) + _trk(lessons[half:], cont=True)
else:
    tracker = _trk(lessons)
back = tracker + '<section class="slot" id="slot160"></section><section class="slot" id="slot161"></section>' + \
    f"""<section class="last"><div class="t">{TITLE}</div><div>{SUB.replace(" чрез ", "<br>чрез ")}</div><br><div>Първо издание</div><div>{ISBN}</div><div>София, 2026</div><br><div>Всички права запазени © Издателство Златен Ключ, 2026</div></section>"""
SUF = os.environ.get('SUF', '')
open(f'out/v{SUF}.html', 'w', encoding='utf-8').write(f'<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body>{front}<main>{body}</main>{back}</body></html>')
doc = HTML(f'out/v{SUF}.html', base_url='out/').render(); doc.metadata.title = TITLE
doc.write_pdf(f'out/v{SUF}.pdf'); print('pages', len(doc.pages), 'lessons', len(lessons))
