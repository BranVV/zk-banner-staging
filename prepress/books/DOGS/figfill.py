"""v05: празното в края на глава без таблица се пълни с по-големи картинки от същата глава (не с „Моите бележки“).
Картинка расте до цялата ширина на текста; приема се само ако главата не мени страниците си и не се появява
празнина над 20% от страница вътре в главата."""
import json, subprocess, re, os, sys
from PIL import Image
PT, LD = sys.argv[1], sys.argv[2]; CHS = sys.argv[3].split(',')
env = dict(os.environ, SUF='fit', CHBRK='page'); F = 'out/figfit.json'; H = 184.0
TW = 121.0; IMGW = float(os.environ.get('IMGW', 105)); PHW = float(os.environ.get('PHW', 80))
PHOTO = {f"image{n}" for n in (18, 19, 20, 21, 56, 61, 62, 63)}
LABS = ['Въведение'] + [f'Глава {i}' for i in range(1, 15)] + ['Приложения']
B = json.load(open('out/blocks.json')); figs = {}; ch = None
for b in B:
    if b['t'] == 'Heading 1':
        t = re.sub('<[^>]+>', '', b['x']); m = re.match(r'Глава (\d+)', t); ch = f'Глава {m.group(1)}' if m else ch
    if b['t'] == 'img' and ch: figs.setdefault(ch, []).append(b['name'])
def ratio(n):
    p = f'out/newimg/{n}.png'; w, h = Image.open(p if os.path.exists(p) else f'out/img/{n}.png').size; return w / h
def cur(n, fit):
    r = ratio(n); mw = PHW if n in PHOTO else IMGW; mh = mw / r
    if n in fit['h']: mh = min(mh, fit['h'][n])
    if n in fit['big']: mh = fit['big'][n]
    return min(mh, TW / r)
def build(fit):
    json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
    subprocess.run(['python3', 'build.py', PT, LD], capture_output=True, env=env)
    rep = json.load(open('out/layoutfit.json')); starts = []
    for p in range(1, len(rep) + 1):
        t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'out/vfit.pdf', '-'], capture_output=True, text=True).stdout
        if re.match(r'(ГЛАВА\d|ПРИЛОЖЕНИЯ|ВЪВЕДЕНИЕ)', re.sub(r'\s', '', t)[:20]): starts.append(p)
    return rep, starts
def span(starts, rep, l):
    i = LABS.index(l); s = starts[i]; e = starts[i + 1] - 1 if i + 1 < len(starts) else len(rep) - 3
    return s, e
fit = json.load(open(F)); fit.setdefault('big', {})
rep, starts = build(fit); assert len(starts) == 16 and len(rep) == 162
for l in CHS:
    s, e = span(starts, rep, l)
    mid0 = max([rep[p - 1]['gap'] for p in range(s, e)] + [0])
    cands = sorted(figs.get(l, []), key=lambda n: -(TW / ratio(n) - cur(n, fit)))
    for n in cands:
        g = rep[e - 1]['gap'] * H
        if g < 15: break
        c = cur(n, fit); full = TW / ratio(n)
        if full - c < 2: continue
        for tgt in (min(full, c + g - 6), c + (min(full, c + g - 6) - c) / 2):
            if tgt - c < 2: continue
            old = (fit['h'].get(n), fit['big'].get(n)); fit['h'].pop(n, None); fit['big'][n] = round(tgt, 1)
            r2, s2 = build(fit)
            ok = len(r2) == 162 and len(s2) == 16 and span(s2, r2, l) == (s, e)
            if ok:
                mid = max([r2[p - 1]['gap'] for p in range(s, e)] + [0])
                ok = mid <= max(mid0, 0.2) and r2[e - 1]['gap'] * H < g - 1
            print(l, n, round(c, 1), '->', round(tgt, 1), 'ok' if ok else 'no', round(r2[e - 1]['gap'] * H) if ok else '')
            if ok: rep = r2; break
            if old[0] is not None: fit['h'][n] = old[0]
            if old[1] is not None: fit['big'][n] = old[1]
            else: fit['big'].pop(n, None)
    print('ГОТОВО', l, round(rep[e - 1]['gap'] * H))
json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1); build(fit)
