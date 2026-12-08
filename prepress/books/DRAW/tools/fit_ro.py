"""Смалява картинки, които са избутани на нова страница и оставят голяма празнина на предишната.
python3 tools/fit.py ШРИФТ МЕЖДУРЕДИЕ ИТЕРАЦИИ -> fit.json (imgw)"""
import fitz, json, subprocess, sys
F, L, N = sys.argv[1], sys.argv[2], int(sys.argv[3])
MM = 72/25.4
B = json.load(open('blocks_bg.json'))
IMG = [i for i, b in enumerate(B) if b['t'] == 'img']
fit = json.load(open('fit_ro.json')) if __import__('os').path.exists('fit_ro.json') else {}
fit.setdefault('imgw', {})
for it in range(N):
    json.dump(fit, open('fit_ro.json', 'w'), indent=0)
    r = subprocess.run(['python3', 'build_ro.py', F, L, 'fit'], capture_output=True, text=True); print(r.stdout.strip())
    d = fitz.open('out/body_fit.pdf')
    pos = []
    for p in d:
        for info in sorted(p.get_image_info(), key=lambda x: x['bbox'][1]):
            pos.append((p.number, info['bbox']))
    assert len(pos) == len(IMG), (len(pos), len(IMG))
    changed = 0
    for k, (pn, bb) in enumerate(pos):
        top = bb[1]/MM - 5
        if top > 16 or pn == 0: continue          # картинката не е най-горе на страницата
        prev = d[pn-1]
        ys = [b[3] for b in prev.get_text('blocks') if b[4].strip() and not b[4].strip().isdigit()] + [x['bbox'][3] for x in prev.get_image_info()]
        gap = (215-19) - max(ys)/MM - 4
        h = (bb[3]-bb[1])/MM
        if gap > 35 and gap >= 0.72*h:
            i = IMG[k]; w0 = fit['imgw'].get(str(i), B[i]['w'])
            fit['imgw'][str(i)] = round(w0*min(1, gap/h)*0.97, 1); changed += 1
            print('  img', i, 'стр.', pn+1, f'празно {gap:.0f} мм, h {h:.0f} мм ->', fit['imgw'][str(i)])
    if not changed: break
json.dump(fit, open('fit_ro.json', 'w'), indent=0)
