"""Rewrite baked-in captions in the infographics.
recap(src, dst, jobs): each job = dict(box=(x0,y0,x1,y1), text=..., size=px, wght=..., wdth=..., align='left'|'center', bg=254, fill=20, pad=14)
The box is wiped to bg and the text is wrapped inside it, vertically centred."""
from PIL import Image, ImageDraw, ImageFont

ROBOTO = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'


def font(size, wght=500, wdth=88):
    f = ImageFont.truetype(ROBOTO, size)
    axes = {a['name']: a for a in f.get_variation_axes()}
    vals = []
    for a in f.get_variation_axes():
        n = a['name'].lower() if isinstance(a['name'], str) else a['name'].decode().lower()
        vals.append(wdth if 'wid' in n else wght)
    f.set_variation_by_axes(vals)
    return f


def wrap(d, text, f, w):
    out = []
    for para in text.split('\n'):
        line = ''
        for word in para.split():
            t = (line + ' ' + word).strip()
            if d.textlength(t, font=f) <= w:
                line = t
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def fit(d, j):
    x0, y0, x1, y1 = j['box']
    size = j['size']
    while True:
        f = font(size, j.get('wght', 500), j.get('wdth', 88))
        lines = wrap(d, j['text'], f, x1 - x0 - 2 * j.get('pad', 14))
        if len(lines) * int(size * j.get('lead', 1.18)) <= y1 - y0 - 2 * j.get('vpad', 6) or size < 18:
            return size
        size -= 1


def recap(src, dst, jobs, uniform=True):
    im = Image.open(src).convert('L')
    d = ImageDraw.Draw(im)
    if uniform:
        m = min(fit(d, j) for j in jobs)
        jobs = [dict(j, size=m) for j in jobs]
    for j in jobs:
        x0, y0, x1, y1 = j['box']
        w = j.get('wipe', j['box'])
        for r in (w if isinstance(w, list) else [w]):
            d.rectangle(r, fill=j.get('bg', 254))
        pad = j.get('pad', 14)
        size = j['size']
        while True:
            f = font(size, j.get('wght', 500), j.get('wdth', 88))
            lines = wrap(d, j['text'], f, x1 - x0 - 2 * pad)
            lh = int(size * j.get('lead', 1.18))
            if len(lines) * lh <= y1 - y0 - 2 * j.get('vpad', 6) or size < 18:
                break
            size -= 1
        th = len(lines) * lh
        y = y0 + (y1 - y0 - th) // 2
        for ln in lines:
            tw = d.textlength(ln, font=f)
            x = x0 + pad if j.get('align', 'left') == 'left' else x0 + (x1 - x0 - tw) / 2
            d.text((x, y), ln, font=f, fill=j.get('fill', 20))
            y += lh
    im.save(dst)
    return im
