"""Глави от нова страница + точно 162: стяга междуредието на глави с почти празна последна страница,
после пълни остатъка в края на всяка глава (редове в таблици-дневници или „Моите бележки“)."""
import json, subprocess, re, os, sys
PT, LD = sys.argv[1], sys.argv[2]; TARGET = 162
env = dict(os.environ, SUF='fit', CHBRK='page')
F = 'out/figfit.json'
LABS = ['Въведение'] + [f'Глава {i}' for i in range(1, 15)] + ['Приложения']
def build():
    json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
    r = subprocess.run(['python3', 'build.py', PT, LD], capture_output=True, text=True, env=env)
    rep = json.load(open('out/layoutfit.json'))
    starts = []
    for p in range(1, len(rep) + 1):
        t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'out/vfit.pdf', '-'], capture_output=True, text=True).stdout
        if re.match(r'(ГЛАВА\d|ПРИЛОЖЕНИЯ|ВЪВЕДЕНИЕ)', re.sub(r'\s', '', t)[:20]): starts.append(p)
    assert len(starts) == 16, starts
    ends = [s - 1 for s in starts[1:]] + [len(rep) - 3]
    return rep, dict(zip(LABS, ends))
fit = json.load(open(F))
for k in ('chl', 'notes', 'rows', 'rowh'): fit.setdefault(k, {})
fit['notes'] = {}; fit['rows'] = {}; fit['rowh'] = {}
if os.environ.get('RESET'): fit['chl'] = {}
for it in range(25):
    rep, ends = build(); n = len(rep)
    print(it, 'pages', n, {l: round(rep[e - 1]['gap'], 2) for l, e in ends.items()})
    if n <= TARGET: break
    # най-празната последна страница, която още може да се стяга
    cand = sorted([(rep[e - 1]['gap'], l) for l, e in ends.items() if fit['chl'].get(l, float(LD)) > 1.19], reverse=True)
    g, l = cand[0]
    fit['chl'][l] = round(fit['chl'].get(l, float(LD)) - 0.02, 3)
print('chl', fit['chl'])
json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)

# ---- запълване на края на главите ----
TABLE_END = {'Глава 3': ('rows', 'Чеклист за подготовка на дома', 7.3), 'Глава 4': ('rows', 'Дневник за хигиенните навици', 10.9),
             'Глава 6': ('rows', 'Пример за запис на разходка', 7.3), 'Глава 7': ('rows', 'Дневник на епизодите на лаене', 10.9),
             'Глава 10': ('rowh', 'План на заниманията за седмицата', 7)}
H = 184.0
import importlib.util
POOLN = {}
src = open('build.py').read(); i = src.index('POOL = {'); j = src.index('def tkey')
ns = {}; exec(src[i:j], ns); POOLN = ns['POOL']
rep, ends = build(); base_ends = dict(ends); assert len(rep) == TARGET
def plan(l, g):
    if g < 14: return None
    if l in TABLE_END:
        kind, t, rh = TABLE_END[l]
        if kind == 'rows':
            k = min(int((g - 4) // rh), len(POOLN.get(t, []))); return ('rows', t, k) if k > 0 else None
        return ('rowh', t, round(7.0 + (g - 8) / 7 * 0.92, 1))
    return None   # v05: без „Моите бележки“ (Bran 07.12.2026)
def apply(ch, sign=1):
    kind, key, v = ch
    if kind == 'rowh': fit['rowh'][key] = v if sign > 0 else None
    else:
        d = fit[kind]; d[key] = d.get(key, 0) + sign * v
    for k in ('rowh',): fit[k] = {a: b for a, b in fit[k].items() if b}
gaps = {l: rep[e - 1]['gap'] * H for l, e in ends.items()}
todo = {l: plan(l, g) for l, g in gaps.items()}; todo = {l: c for l, c in todo.items() if c}
print('plan', todo)
for l, c in todo.items(): apply(c)
for rnd in range(6):
    rep, ends = build()
    bad = [l for l in todo if ends[l] != base_ends[l] or (l == 'Приложения' and len(rep) != TARGET)]
    bad += [l for l in todo if l not in bad and rep[ends[l] - 1]['gap'] * H < 1]
    print('round', rnd, len(rep), 'overflow', bad)
    if not bad and len(rep) == TARGET: break
    for l in bad:   # стъпка назад: един ред / линия по-малко, или по-нисък ред
        kind, key, v = todo[l]
        if kind == 'rowh':
            fit['rowh'][key] = round(fit['rowh'][key] - 1.5, 1)
        else:
            fit[kind][key] -= 1
json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
rep, ends = build(); print('final', len(rep), {l: round(rep[e - 1]['gap'] * H) for l, e in ends.items()})
print(fit['notes'], fit['rows'], fit['rowh'])
