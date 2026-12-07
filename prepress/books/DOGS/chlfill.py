"""v05: остатъкът в края на глава без таблица/картинка се разпределя с малко по-голямо междуредие в главата
(до +0.06), стига главата да не мени страниците си."""
import json, subprocess, re, os, sys
PT, LD = sys.argv[1], float(sys.argv[2]); CHS = sys.argv[3].split(',')
env = dict(os.environ, SUF='fit', CHBRK='page'); F = 'out/figfit.json'
LABS = ['Въведение'] + [f'Глава {i}' for i in range(1, 15)] + ['Приложения']
def build(fit):
    json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
    subprocess.run(['python3', 'build.py', PT, str(LD)], capture_output=True, env=env)
    rep = json.load(open('out/layoutfit.json')); st = []
    for p in range(1, len(rep) + 1):
        t = subprocess.run(['pdftotext', '-f', str(p), '-l', str(p), 'out/vfit.pdf', '-'], capture_output=True, text=True).stdout
        if re.match(r'(ГЛАВА\d|ПРИЛОЖЕНИЯ|ВЪВЕДЕНИЕ)', re.sub(r'\s', '', t)[:20]): st.append(p)
    return rep, st
fit = json.load(open(F)); rep, st0 = build(fit)
for l in CHS:
    base = fit['chl'].get(l, LD); best = base
    for v in [round(base + d, 3) for d in (0.06, 0.045, 0.03, 0.015)]:
        fit['chl'][l] = v; rep, st = build(fit)
        if len(rep) == 162 and st == st0:
            best = v; break
    fit['chl'][l] = best; rep, st = build(fit)
    i = LABS.index(l); e = st[i + 1] - 1 if i + 1 < len(st) else len(rep) - 3
    print(l, base, '->', best, 'gap', round(rep[e - 1]['gap'] * 184))
json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
