"""Запълване на празнините пред картинките (Щастливо куче).
python3 fit.py <pt> <lead> [passes]  -> out/figfit.json (h: височина в мм, mv: преместване с N блока напред)
Правило: картинка, избутана на нова страница, се смалява до празнината, ако празнината е >= 72% от височината ѝ;
иначе се мести след следващия блок текст (до 4 блока). По-силно смаляване не се прави."""
import sys, json, subprocess, os
PT, LD = sys.argv[1], sys.argv[2]; PASSES = int(sys.argv[3]) if len(sys.argv) > 3 else 6
PX = 25.4 / 96
F = 'out/figfit.json'
fit = json.load(open(F)) if os.path.exists(F) else {'h': {}, 'mv': {}}
fit.setdefault('o', {})
for k in ('chl', 'notes', 'rows', 'rowh', 'big'): fit.setdefault(k, {})
env = dict(os.environ, SUF='fit')
KEEP = {k: fit.get(k, {}) for k in ('chl', 'notes', 'rows', 'rowh', 'big')}
for it in range(PASSES):
    json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
    r = subprocess.run(['python3', 'build.py', PT, LD], capture_output=True, text=True, env=env)
    print(it, r.stdout.strip().split('\n')[0])
    rep = json.load(open('out/layoutfit.json'))
    ch = 0
    for p in range(1, len(rep)):
        f = rep[p].get('first'); prev = rep[p - 1]
        if not f or prev.get('first') is None and prev.get('gap', 0) < 0.12: continue
        name, H, IH = f; g = prev.get('gap_px', 0)
        if g < 0.12 * rep[p]['h']: continue
        o = fit['o'].setdefault(name, IH * PX)   # първоначалната височина, мм
        if (g - (H - IH) - 3) * PX >= 0.72 * o:
            cur = fit['h'].get(name)
            # височината на картинката без надписа ~ H - 6 мм за надпис/полета
            newh = (g - (H - IH) - 3) * PX
            if cur is None or newh < cur - .5:
                fit['h'][name] = round(newh, 1); ch += 1
        elif fit['mv'].get(name, 0) > -3:   # Bran 07.12.2026: картинката отива на горната страница (преди последния абзац)
            fit['mv'][name] = fit['mv'].get(name, 0) - 1; ch += 1
    print('   changes', ch)
    if not ch: break
json.dump(fit, open(F, 'w'), ensure_ascii=False, indent=1)
