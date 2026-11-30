"""Прерисува цели редове „Дълб.: N мм“ (само RO) и „Ниво: N рафта“ (RS и RO) с един шрифт,
за да няма разминаване между копираните цифри и новия текст."""
import json, re
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from ocrlines import ocr, lines
from imgtr import FB, colors, fit_size

SKIP = {'image2', 'image9', 'image29', 'image42', 'image60'}
LOG = json.load(open('out/img2_ro/_log.json'))


def build(t, L):
    n = re.findall(r'\d+', t)
    if t.startswith('Дълб'):
        return None if L == 'rs' else f'Adânc.: {n[0]} mm'
    if t.startswith('Ниво'):
        return {'rs': f'Police: {n[0]}', 'ro': f'Rafturi: {n[0]}'}[L]


def job(f):
    name = f.split('/')[-1][:-4]
    if name in SKIP: return []
    want = [t for t, r in LOG[f]['done'] if r == 'tokens' and (t.startswith('Дълб') or t.startswith('Ниво'))]
    if not want: return []
    LS = lines(ocr(f))
    res = []
    for l in LS:
        if l['text'] in want:
            x0, y0, x1, y1 = [int(v) for v in l['box']]
            cy = (y0 + y1) / 2
            right = [m['box'][0] for m in LS if m is not l and m['box'][0] > x1 and abs((m['box'][1] + m['box'][3]) / 2 - cy) < 15]
            lim = int(min(right)) - 18 if right else x1 + 160
            res.append((f, l['text'], (x0, y0, x1, y1), lim))
    return res


if __name__ == '__main__':
    with Pool(8) as p: R = sum(p.map(job, sorted(LOG)), [])
    print(len(R), 'lines')
    for L in ('rs', 'ro'):
        cache = {}
        for f, t, (x0, y0, x1, y1), lim in R:
            nt = build(t, L)
            if not nt: continue
            a = np.array(Image.open(f).convert('L'))
            dst = f.replace('imgsrc', f'out/img2_{L}')
            im = cache.setdefault(dst, Image.open(dst).convert('L'))
            bg, fg = colors(a, (x0, y0, x1, y1))
            # мастило на оригинала: горе по главните букви, основна линия = долу без опашки
            inner = np.abs(a[y0 - 4:y1 + 4, x0 - 4:x1 + 4].astype(int) - bg) > 70
            rows = np.where(inner.any(1))[0]
            top = y0 - 4 + rows[0]
            s = fit_size(FB, 'Д0', 0)  # placeholder
            # размерът: височината на цифрите в оригинала
            digit_h = None
            s = 10
            # намираме размера по височината на главна буква спрямо реда
            hcap = (y1 - y0)
            s = fit_size(FB, t, hcap)
            fnt = ImageFont.truetype(FB, s)
            while fnt.getlength(nt) > lim - x0 and s > 10:
                s -= 1; fnt = ImageFont.truetype(FB, s)
            d = ImageDraw.Draw(im)
            d.rectangle([x0 - 3, y0 - 6, max(x1, lim - 3), y1 + 6], fill=bg)
            # основна линия: горе на главните + височина на главна в шрифта
            capb = ImageFont.truetype(FB, s).getbbox('0')
            d.text((x0, top - capb[1]), nt, font=fnt, fill=fg)
            print(L, dst.split('/')[-1], nt, s)
        for dst, im in cache.items():
            im.save(dst)
