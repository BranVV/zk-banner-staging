"""BG PDF (InDesign) -> структурирани блокове out/bg.json
Блок: {"t": тип, "h": html, "pg": страница}
типове: part, chapter, intro, section, sub, p, bp (болд абзац), li, callout, img, table"""
import pymupdf as fitz, json, html, re, sys
SRC = '/home/claude/dumite/src/body_bg.pdf'
d = fitz.open(SRC)
FIRST, LAST = 6, 160

# картинките по страници (в реда на pdfimages)
imgmap = {}
k = 0
for pn in range(1, len(d) + 1):
    for b in d[pn - 1].get_text('dict')['blocks']:
        pass
import subprocess
lst = subprocess.run(['pdfimages', '-list', SRC], capture_output=True, text=True).stdout.splitlines()[2:]
for row in lst:
    f = row.split()
    imgmap.setdefault(int(f[0]), []).append(int(f[1]))

def span_html(sp):
    t = html.escape(sp['text'])
    return f'<b>{t}</b>' if 'Bold' in sp['font'] and t.strip() else t

blocks = []
def add(t, h, pg, **kw):
    blocks.append(dict(t=t, h=h, pg=pg, **kw))

def join(a, b):
    if not a: return b
    if a.endswith('\xad'): return a[:-1] + b
    if a.endswith('-') and re.search(r'\w-$', a): return a + b
    return a.rstrip() + ' ' + b.lstrip()

for pn in range(FIRST, LAST + 1):
    p = d[pn - 1]
    dr = [x['rect'] for x in p.get_drawings()]
    rules = sorted(r.y0 for r in dr if r.height < 2 and r.width > 100)
    tables = []
    if pn in (146, 147):
        tables = list(p.find_tables(strategy='lines').tables)
    tb_rects = [fitz.Rect(t.bbox) for t in tables]
    items = []
    for b in p.get_text('dict')['blocks']:
        if b['type'] == 1:
            items.append(('img', b['bbox'][1], b)); continue
        for l in b['lines']:
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            y = l['bbox'][1]
            if round(max(s['size'] for s in sp)) == 11 and y > 560: continue  # номер на страница
            if any(fitz.Rect(l['bbox']).intersects(r) for r in tb_rects): continue
            items.append(('ln', y, l))
    for t in tables:
        items.append(('tbl', t.bbox[1], t))
    items.sort(key=lambda x: x[1])
    if pn == FIRST: cur = None  # (тип, html, last_y)
    newpage = True
    def flush():
        global cur
        if cur: add(cur[0], cur[1], pn)
        cur = None
    ii = 0
    for kind, y, obj in items:
        if kind == 'img':
            flush()
            r = fitz.Rect(obj['bbox'])
            idx = imgmap[pn][ii]; ii += 1
            add('img', f'i-{idx:03d}.png', pn, full=(r.height > 500), w=round(r.width), hgt=round(r.height))
            newpage = False
            continue
        if kind == 'tbl':
            flush()
            rows = obj.extract()
            add('table', json.dumps(rows, ensure_ascii=False), pn)
            continue
        l = obj
        sp = [s for s in l['spans'] if s['text'].strip()]
        sz = round(max(s['size'] for s in sp))
        nb = sum(len(s['text']) for s in sp if 'Bold' in s['font']); na = sum(len(s['text']) for s in sp)
        bold = nb / na > 0.9
        txt = ''.join(s['text'] for s in l['spans'])
        h = ''.join(span_html(s) for s in l['spans']).replace('</b><b>', '')
        x0 = l['bbox'][0]
        in_rule = len(rules) >= 2 and any(rules[i] < y < rules[i + 1] for i in range(0, len(rules) - 1, 2))
        if sz == 22: typ = 'part'
        elif sz == 18: typ = 'chapter'
        elif sz == 24 or sz == 48: typ = 'part'
        elif sz == 15: typ = 'section'
        elif in_rule: typ = 'callout'
        elif bold and txt.strip() == txt.strip().upper() and re.search('[А-Я]', txt) and x0 < 68: typ = 'sub'
        elif txt.lstrip().startswith('•'): typ = 'li'
        elif bold: typ = 'bp'
        else: typ = 'p'
        hc = re.sub(r'^\s*(<b>)?\s*•\s*', r'\1', h) if typ == 'li' else h
        newpara = True
        if cur and newpage:
            if typ in ('p', 'bp') and cur[0] in ('p', 'bp', 'li') and x0 < 68: newpara = False
            elif typ in ('p', 'bp') and cur[0] == 'li' and 80 <= x0 < 90: newpara = False
            if not newpara: cur = (cur[0], cur[1], y - 15)
        elif cur:
            ct = cur[0]
            gap = y - cur[2]
            if typ in ('part', 'chapter', 'section', 'callout', 'sub') and ct == typ and gap < 30: newpara = False
            elif typ in ('p', 'bp') and ct in ('p', 'bp', 'li') and gap <= 17.4: newpara = False
            if typ == 'bp' and ct in ('p', 'li') and not newpara: pass
        newpage = False
        if not newpara:
            cur = (cur[0], join(cur[1], hc), y)
        else:
            flush(); cur = (typ, hc, y)
flush()

for b in blocks:
    b['h'] = re.sub(r'\s+', ' ', b['h'].replace('\xad', '')).strip()
    b['h'] = b['h'].replace('</b> <b>', ' ').replace('<b> ', ' <b>').strip()
json.dump(blocks, open('/home/claude/dumite/out/bg.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter
print(len(blocks), Counter(b['t'] for b in blocks))
