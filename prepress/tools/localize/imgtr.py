"""Превежда надписите в картинка: OCR (рус) -> шаблон -> RS/RO -> изтрива и рисува наново.
python3 imgtr.py <lang rs|ro> <src.png> <dst.png>   (или import translate_image)"""
import re, sys, json
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from ocrlines import ocr, lines, CYR
from img_dict import D as _D
D = {re.sub(r'#\s*[xх]\s*#', '#х#', k): v for k, v in _D.items()}

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
LANG = {'rs': 0, 'ro': 1}
RUN = {}
for _k, _v in D.items():
    _p = [x.strip() for x in _k.split('#')]
    _a = [x.strip() for x in _v[0].split('#')]; _b = [x.strip() for x in _v[1].split('#')]
    if len(_p) == len(_a) == len(_b):
        for x, y, z in zip(_p, _a, _b):
            if re.search('[А-Яа-я]', x) and x not in RUN: RUN[x] = (y, z)
    if '#' not in _k: RUN.setdefault(_k, _v)
RUN.update({'мм': ('mm', 'mm'), 'мм.': ('mm.', 'mm.'), 'мм;': ('mm;', 'mm;'), 'мм,': ('mm,', 'mm,'), 'точки': ('tačke', 'puncte'),
            'бр.,': ('kom.,', 'buc.,'), 'бр.': ('kom.', 'buc.'), 'дълж.:': ('duž.:', 'lung.:'), 'дьлж.:': ('duž.:', 'lung.:'), 'шир.:': ('šir.:', 'lăț.:'), 'деб.:': ('deb.:', 'gros.:'), '(': ('(', '('), 'О Крака:': ('Noge:', 'Picioare:'), 'Крака:': ('Noge:', 'Picioare:')})
EXTRA = {}  # допълнителни фрази (напр. имената на проектите), пълнят се отвън


def norm(t):
    t = t.replace('Отстьп', 'Отстъп').replace('НЕЕ В', 'НЕ Е В').replace('КРЬГЛА', 'КРЪГЛА').replace('3A ', 'ЗА ').replace('HA ', 'НА ')
    t = t.replace('па ралелни', 'паралелни').replace('отделениее', 'отделение').replace('Берете', 'Проверете')
    t = re.sub(r'^[°оО@e]\s+(?=[А-Я(])', '', t)
    t = re.sub(r'\s+[-:]\s+(?=[А-Яа-я\d])', ' • ', t)
    t = re.sub(r'\s*[»¢*•·®°]\s*', ' • ', t).replace('НОЕ', 'HDF')
    t = re.sub(r'(\d) ?6p\.', r'\1 бр.', t).replace('3a', 'за')
    t = re.sub(r'ПРОЕКТ (\d+)\s*[-.]?\s+(?=[А-Я])', r'ПРОЕКТ \1 • ', t)
    t = re.sub(r'(\d)\s*[xх]\s*(\d)', r'\1х\2', t)
    t = t.replace('MM', 'мм').strip(' •|„')
    return re.sub(r'\s+', ' ', t)


def tmpl(t):
    nums = re.findall(r'\d+(?:[.,]\d+)?', t)
    return re.sub(r'#\s*[xх]\s*#', '#х#', re.sub(r'\d+(?:[.,]\d+)?', '#', t)), nums


def lookup(text, k):
    t = norm(text)
    if t in EXTRA: return EXTRA[t][k]
    if not re.search('[а-я]', t[1:]) or t.isupper(): pass
    tp, nums = tmpl(t)
    if tp not in D:
        for key in D:
            if key.lower() == tp.lower(): tp = key; break
    tp2 = tp.replace('#х#', '#х#')
    for key in (tp, tp2, tp.replace(' х ', ' x ')):
        if key in D:
            out = D[key][k]
            for n in nums: out = out.replace('#', n, 1)
            return out
    # само „# мм“, „мм“ и подобни
    if re.fullmatch(r'[\d\s.,/xх@Ø]*мм[\s.;]*', t):
        return t.replace('мм', 'mm').replace('х', 'x')
    # проект + име на проект от EXTRA
    m = re.match(r'ПРОЕКТ (\d+) • (.+?)(?: • СХЕМА БЕЗ МАЩАБ)?$', t)
    if m and m.group(2) in EXTRA:
        rest = (' • ' + D['СХЕМА БЕЗ МАЩАБ'][k]) if t.endswith('СХЕМА БЕЗ МАЩАБ') else ''
        return f"{D['ПРОЕКТ #'][k].replace('#', m.group(1))} • {EXTRA[m.group(2)][k]}{rest}"
    return None


def run_tr(t, k):
    t = norm(t)
    for key in (t, t.rstrip(':;,.'), ):
        if key in RUN: return RUN[key][k] + t[len(key):] if key != t else RUN[key][k]
    for key in RUN:
        if key.lower() == t.lower(): return RUN[key][k]
    # дума по дума
    out = []
    for w in t.split():
        if not re.search('[А-Яа-я]', w): out.append(w); continue
        m = re.match(r'^(.*?)([:;,.]*)$', w); base, p = m.group(1), m.group(2)
        hit = next((RUN[x][k] for x in RUN if x.lower() == w.lower()), None)
        if hit is not None: out.append(hit); continue
        hit = next((RUN[x][k] for x in RUN if x.lower() == base.lower()), None)
        if hit is None: return None
        out.append(hit + p)
    return ' '.join(out)


def colors(a, box):
    x0, y0, x1, y1 = box
    H, W = a.shape
    pad = 4
    ring = np.concatenate([a[max(0, y0 - pad):y0, x0:x1].ravel(), a[y1:min(H, y1 + pad), x0:x1].ravel(),
                           a[y0:y1, max(0, x0 - pad):x0].ravel(), a[y0:y1, x1:min(W, x1 + pad)].ravel()])
    bg = int(np.median(ring)) if ring.size else 255
    inner = a[y0:y1, x0:x1].ravel()
    px = inner[np.abs(inner.astype(int) - bg) > 70]
    if not px.size: return bg, (40 if bg > 128 else 255)
    fg = int(np.percentile(px, 30)) if bg > 128 else int(np.percentile(px, 70))
    return bg, fg


def ink(a, box, bg):
    x0, y0, x1, y1 = box
    inner = a[y0:y1, x0:x1]
    return float((np.abs(inner.astype(int) - bg) > 80).mean())


def fit_size(font_path, text, h):
    """размер, при който височината на реалните букви = h"""
    s = max(6, int(h))
    for _ in range(4):
        f = ImageFont.truetype(font_path, s)
        bb = f.getbbox(text)
        th = bb[3] - bb[1]
        if th <= 0: break
        s = max(6, round(s * h / th))
    return s


def _ov(a, b):
    ix = max(0, min(a['left'] + a['width'], b['left'] + b['width']) - max(a['left'], b['left']))
    iy = max(0, min(a['top'] + a['height'], b['top'] + b['height']) - max(a['top'], b['top']))
    return ix * iy / max(1, min(a['width'] * a['height'], b['width'] * b['height']))


def merge_rows(r1, r2):
    out = list(r1)
    for r in r2:
        hit = [q for q in out if _ov(q, r) > 0.3]
        if not hit: out.append(r)
        elif all(r['conf'] > q['conf'] + 5 and len(r['text']) >= len(q['text']) for q in hit):
            for q in hit: out.remove(q)
            out.append(r)
    return out


def token_line(im, a, d, ln, k, done, miss, REPL, MM_T, MM_DONE):
    """ред с числа: кирилските думи се рисуват наново, а числата и символите се копират като пиксели от оригинала"""
    W = [dict(w, text=re.sub(r'^6p\.', 'бр.', w['text'])) for w in sorted(ln['words'], key=lambda q: q['left'])]
    groups = []
    for w in W:
        cyr = bool(re.search('[А-Яа-я]', w['text']))
        if groups and groups[-1][0] == cyr and cyr: groups[-1][1].append(w)
        else: groups.append([cyr, [w]])
    if not any(g[0] for g in groups): return True
    x0 = int(min(w['left'] for w in W)); y0 = int(min(w['top'] for w in W)) - 2
    x1 = int(max(w['left'] + w['width'] for w in W)); y1 = int(max(w['top'] + w['height'] for w in W)) + 3
    bg, fg = colors(a, (x0 - 3, y0, x1 + 3, y1))
    pieces = []
    for cyr, ws in groups:
        gx0 = int(min(w['left'] for w in ws)); gx1 = int(max(w['left'] + w['width'] for w in ws))
        if cyr:
            t = ' '.join(w['text'] for w in ws); tr = run_tr(t, k)
            for w in ws:
                if w['text'] in ('мм', 'MM'):
                    _b = (int(w['left']), int(w['top']), int(w['left'] + w['width']), int(w['top'] + w['height']))
                    MM_T.append((a[_b[1]:_b[3], _b[0]:_b[2]].copy(), FB, 0)); MM_DONE.append(_b)
            if tr is None: return False
            # размер: по височината на главните букви/цифрите в реда
            _hs = sorted(w['height'] for g in groups if not g[0] for w in g[1] if re.fullmatch(r'\d+[.,;]?', w['text'])); hd = _hs[len(_hs) // 2] if _hs else None
            ref = hd if hd else max(w['height'] for w in ws)
            fp = FB if ink(a, (gx0, y0, gx1, y1), bg) > 0.22 else FR
            f = ImageFont.truetype(fp, fit_size(fp, '0' if hd else norm(t), ref))
            pieces.append(('t', tr, f, gx0, gx1))
        else:
            for w in ws:
                wx0, wx1 = int(w['left']) - 1, int(w['left'] + w['width']) + 1
                if False: pass
                pieces.append(('c', im.crop((wx0, y0, wx1, y1)).copy(), None, wx0, wx1))
    # подредба отляво надясно с оригиналните междини
    gaps = [pieces[i + 1][3] - pieces[i][4] for i in range(len(pieces) - 1)]
    widths = []
    for p in pieces:
        if p[0] == 't': bb = p[2].getbbox(p[1]); widths.append(bb[2] - bb[0])
        else: widths.append(p[1].width)
    total = sum(widths) + sum(max(6, g) for g in gaps)
    avail = x1 - x0
    right = x1
    while right < im.width - 2 and right < x1 + 400:
        col = a[y0:y1, right]
        if np.abs(col.astype(int) - bg).max() > 40: break
        right += 1
    avail = max(avail, right - x0 - 6)
    if total > avail * 1.0:
        sc = avail / total
        np_ = []
        for p in pieces:
            if p[0] == 't': np_.append(('t', p[1], ImageFont.truetype(p[2].path, max(6, int(p[2].size * sc))), p[3], p[4]))
            else: np_.append(('c', p[1].resize((max(1, int(p[1].width * sc)), max(1, int(p[1].height * sc))), Image.LANCZOS), None, p[3], p[4]))
        pieces = np_; gaps = [g * sc for g in gaps]
        widths = []
        for p in pieces:
            if p[0] == 't': bb = p[2].getbbox(p[1]); widths.append(bb[2] - bb[0])
            else: widths.append(p[1].width)
        total = sum(widths) + sum(max(4, g) for g in gaps)
    centered = not groups[0][0] and len(ln['text']) < 18
    cx = (x0 + x1) / 2
    start = cx - total / 2 if centered and total > (x1 - x0) else x0
    if start < 2: start = 2
    d.rectangle((x0 - 3, y0, x1 + 3, y1), fill=bg)
    x = start
    _dg = [w['top'] + w['height'] for w in W if re.fullmatch(r'[\d.,/xх×]+', w['text'])]
    base = sorted(_dg)[len(_dg) // 2] if _dg else sorted(w['top'] + w['height'] for w in W)[len(W) // 2]
    for i, p in enumerate(pieces):
        if p[0] == 't':
            bb = p[2].getbbox(p[1]); d.text((x - bb[0], base), p[1], font=p[2], fill=fg, anchor='ls')
        else:
            im.paste(p[1], (int(x), y0))
        x += widths[i] + (max(6, gaps[i]) if i < len(gaps) else 0)
    REPL.append((x0 - 3, y0, max(x1, int(x)) + 3, y1))
    done.append((ln['text'], 'tokens'))
    return True


def translate_image(src, dst, lang, log=None):
    k = LANG[lang]
    im = Image.open(src).convert('L')
    big = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    import os as _os; _tmp = f'/tmp/_big_{_os.getpid()}.png'; big.save(_tmp)
    r2 = [dict(r, left=r['left'] / 2, top=r['top'] / 2, width=r['width'] / 2, height=r['height'] / 2) for r in ocr(_tmp)]
    _tb = f'/tmp/_bin_{_os.getpid()}.png'
    big.point(lambda v: 0 if v < 100 else 255).save(_tb)
    r3 = [dict(r, left=r['left'] / 2, top=r['top'] / 2, width=r['width'] / 2, height=r['height'] / 2) for r in ocr(_tb)]
    rows = merge_rows(merge_rows(ocr(src), r2), r3)
    a = np.array(im)
    d = ImageDraw.Draw(im)
    done, miss = [], []
    MM_T, MM_DONE, REPL = [], [], []
    for ln in lines(rows):
        if not ln['cyr']: continue
        if re.search(r'\d', ln['text']) and not re.match(r'^\s*ПРОЕКТ', norm(ln['text'])):
            if token_line(im, a, d, ln, k, done, miss, REPL, MM_T, MM_DONE): continue
        tr = lookup(ln['text'], k)
        if tr is None:
            letters = re.sub(r'[^А-Яа-я]', '', ln['text'])
            if len(letters) >= 3: miss.append(ln['text'])
            continue
        x0, y0, x1, y1 = [int(round(v)) for v in ln['box']]
        if re.search(r'\d', ln['text']):
            if not re.match(r'^\s*ПРОЕКТ', norm(ln['text'])) and token_line(im, a, d, ln, k, done, miss, REPL, MM_T, MM_DONE): continue
        if re.fullmatch(r'[^А-Яа-я]*', re.sub(r'мм|MM|мм\.', '', ln['text'])):
            # само числа + „мм“: сменяме само думата „мм“, числата и символите остават оригинални
            for w in ln['words']:
                if re.fullmatch(r'(мм|MM|мм[.;,]?)', w['text']):
                    wx0, wy0, wx1, wy1 = int(w['left']), int(w['top']), int(w['left'] + w['width']), int(w['top'] + w['height'])
                    wb = (wx0 - 2, wy0 - 3, wx1 + 2, wy1 + 2)
                    bg, fg = colors(a, wb)
                    hh = max(q['height'] for q in ln['words'])
                    fp_ = FB if ink(a, (x0, y0, x1, y1), bg) > 0.28 else FR
                    f = ImageFont.truetype(fp_, fit_size(fp_, 'mm', wy1 - wy0))
                    d.rectangle(wb, fill=bg)
                    d.text((wx0, wy1), 'mm' + w['text'][2:], font=f, fill=fg, anchor='ls')
                    MM_T.append((a[wy0:wy1, wx0:wx1].copy(), fp_, fg))
                    MM_DONE.append((wx0, wy0, wx1, wy1))
            done.append((ln['text'], 'mm'))
            continue
        box = (x0 - 3, y0 - 3, x1 + 3, y1 + 3)
        bg, fg = colors(a, box)
        orig = norm(ln['text'])
        # болд или не: сравняваме мастилото с пробно рендерирани варианти
        r_ink = ink(a, (x0, y0, x1, y1), bg)
        best = None
        for fp in (FB, FR):
            s = fit_size(fp, orig, y1 - y0)
            f = ImageFont.truetype(fp, s)
            t = Image.new('L', (x1 - x0 + 40, y1 - y0 + 20), 255)
            ImageDraw.Draw(t).text((0, 0), orig, font=f, fill=0)
            ta = np.array(t); ys, xs = np.where(ta < 128)
            if not len(xs): continue
            sub = ta[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            e = abs(float((sub < 128).mean()) - r_ink)
            if best is None or e < best[0]: best = (e, fp, s)
        if best is None: continue
        _, fp, s = best
        f = ImageFont.truetype(fp, s)
        ob = f.getbbox(orig); ow = ob[2] - ob[0]
        sc = (x1 - x0) / ow if ow else 1  # корекция на ширината (OCR кутията спрямо рендера)
        s = max(6, int(s * min(1.1, max(0.85, sc))))
        f = ImageFont.truetype(fp, s)
        tb = f.getbbox(tr); tw = tb[2] - tb[0]
        avail = (x1 - x0) * 1.03 + 6
        if tw > avail:
            # дали има свободно място вдясно (еднакъв фон)
            right = x1
            while right < im.width - 2 and right < x1 + (tw - (x1 - x0)) + 6:
                col = a[y0:y1, right]
                if np.abs(col.astype(int) - bg).max() > 40: break
                right += 1
            avail = max(avail, right - x0 - 4)
            if tw > avail:
                s = max(6, int(s * avail / tw)); f = ImageFont.truetype(fp, s)
                tb = f.getbbox(tr); tw = tb[2] - tb[0]
        d.rectangle(box, fill=bg)
        centered = bool(re.match(r'^[\d(@Ø]', orig)) and len(orig) < 16
        x = (x0 + x1) / 2 - tw / 2 - tb[0] if centered else x0 - tb[0]
        cy = (y0 + y1) / 2
        d.text((x, cy), tr, font=f, fill=fg, anchor='lm')
        done.append((ln['text'], tr))
    # „мм“, пропуснати от OCR: търсим същия глиф по шаблон
    import cv2
    seen = list(MM_DONE) + [tuple(b) for b in REPL]
    for t, fp_, _ in MM_T[:3]:
        if t.size == 0 or t.shape[0] < 6: continue
        res = cv2.matchTemplate(a, t, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where(res > 0.88)
        for y, x in sorted(zip(ys, xs), key=lambda p: -res[p[0], p[1]]):
            bx = (x, y, x + t.shape[1], y + t.shape[0])
            if any(not (bx[2] < q[0] or bx[0] > q[2] or bx[3] < q[1] or bx[1] > q[3]) for q in seen): continue
            seen.append(bx)
            wb = (bx[0] - 2, bx[1] - 3, bx[2] + 2, bx[3] + 2)
            bg, fg = colors(a, wb)
            f = ImageFont.truetype(fp_, fit_size(fp_, 'mm', t.shape[0]))
            d.rectangle(wb, fill=bg); d.text((bx[0], bx[3]), 'mm', font=f, fill=fg, anchor='ls')
            done.append(('мм*', 'mm'))
    im.save(dst)
    if log is not None: log[src] = {'done': done, 'miss': miss}
    return done, miss


if __name__ == '__main__':
    done, miss = translate_image(sys.argv[2], sys.argv[3], sys.argv[1])
    for a_, b_ in done: print('OK ', a_, '->', b_)
    for m in miss: print('MISS', m)
