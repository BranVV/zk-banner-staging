"""Превод на текста в картинка по спецификация.
spec: {"src": "i-003.png", "items": [ {"erase": [x0,y0,x1,y1]} | {"box":[x0,y0,x1,y1], "t":"текст", "f":"serif|serifb|sans|sansb|sansi", "s":30, "a":"c|l|r", "v":"t|c", "col":60, "lh":1.18, "noerase":0, "pad":2} ]}
Всеки текстов item по подразбиране първо изтрива своя box (запълва с медианата на рамката му)."""
import json, sys, statistics
from PIL import Image, ImageDraw, ImageFont
F = {
    'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf',
    'serifb': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
    'seriti': '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf',
    'sans': '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf',
    'sansb': '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
    'sansbi': '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf',
    'sansi': '/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf',
    'narrow': '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf',
    'narrowb': '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf',
    'narrowi': '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Italic.ttf',
    'narrowbi': '/usr/share/fonts/truetype/liberation/LiberationSansNarrow-BoldItalic.ttf',
    'dv': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
    'dvb': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    'kalam': '/home/claude/dumite/fonts/Kalam-Bold.ttf',
    'caveat': '/home/claude/dumite/fonts/Caveat-Medium.ttf',
    'caveatb': '/home/claude/dumite/fonts/Caveat-Bold.ttf',
    'brush': '/home/claude/dumite/fonts/CaveatBrush.ttf',
    'interi': '/usr/share/fonts/opentype/inter/Inter-SemiBoldItalic.otf',
    'inter': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
    'interx': '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',
    'interm': '/usr/share/fonts/opentype/inter/Inter-Medium.otf',
    'interr': '/usr/share/fonts/opentype/inter/Inter-Regular.otf',
}

def border_median(im, b):
    x0, y0, x1, y1 = b
    px = []
    for x in range(max(0, x0 - 2), min(im.width, x1 + 2)):
        for y in (max(0, y0 - 2), min(im.height - 1, y1 + 1)):
            px.append(im.getpixel((x, y)))
    for y in range(max(0, y0 - 2), min(im.height, y1 + 2)):
        for x in (max(0, x0 - 2), min(im.width - 1, x1 + 1)):
            px.append(im.getpixel((x, y)))
    return int(statistics.median(px))

def wrap(d, text, font, width):
    out = []
    for para in text.split('\n'):
        words = para.split(' '); cur = ''
        for w in words:
            t = (cur + ' ' + w).strip()
            if d.textlength(t, font=font) <= width or not cur: cur = t
            else: out.append(cur); cur = w
        out.append(cur)
    return out

def render(spec, srcdir, dst):
    im = Image.open(f"{srcdir}/{spec['src']}").convert('L')
    d = ImageDraw.Draw(im)
    for it in spec['items']:
        if 'line' in it:
            d.line(it['line'], fill=it.get('col', 40), width=it.get('w', 4)); continue
        if 'erase' in it:
            b = it['erase']; fill = it.get('fill', border_median(im, b))
            d.rectangle(b, fill=fill); continue
        b = it['box']
        if it.get('inpaint'):
            import numpy as np, cv2
            eb = it.get('eb', b); a = np.array(im)
            reg = a[eb[1]:eb[3], eb[0]:eb[2]].astype(int)
            bg = np.percentile(reg, 80) if it.get('col', 60) <= 128 else np.percentile(reg, 20)
            m = np.zeros_like(a, dtype=np.uint8)
            sub = (reg < bg - 35) if it.get('col', 60) <= 128 else (reg > bg + 35)
            m[eb[1]:eb[3], eb[0]:eb[2]] = sub.astype(np.uint8) * 255
            m = cv2.dilate(m, np.ones((5, 5), np.uint8))
            a = cv2.inpaint(a, m, 6, cv2.INPAINT_TELEA)
            im.paste(Image.fromarray(a)); d = ImageDraw.Draw(im)
        elif not it.get('noerase'):
            eb = it.get('eb', b)
            if 'fill' in it: fill = it['fill']
            elif it.get('bgmode') == 'inner':
                px = sorted(im.crop(eb).get_flattened_data()); q = 0.3 if it.get('col', 60) > 128 else 0.8
                fill = px[int(len(px) * q)]
            else: fill = border_median(im, eb)
            d.rectangle(eb, fill=fill)
        x0, y0, x1, y1 = b; pad = it.get('pad', 0)
        W = x1 - x0 - 2 * pad; H = y1 - y0
        size = it.get('s', 30); lh = it.get('lh', 1.18)
        if 'rot' in it:
            font = ImageFont.truetype(F[it.get('f', 'seriti')], it.get('s', 30)); lh = it.get('lh', 1.1)
            lines = it['t'].split('\n'); size = it.get('s', 30)
            Wl = int(max(d.textlength(l, font=font) for l in lines)) + 20; Hl = int(size * lh * len(lines)) + 20
            lay = Image.new('L', (Wl, Hl), 0); ld = ImageDraw.Draw(lay)
            for k, l in enumerate(lines):
                w = ld.textlength(l, font=font); ax = {'c': (Wl - w) / 2, 'l': 10}.get(it.get('a', 'l'), 10)
                ld.text((ax, 10 + k * size * lh), l, font=font, fill=255)
            lay = lay.rotate(it['rot'], resample=Image.BICUBIC, expand=True)
            cx = (x0 + x1) / 2 - lay.width / 2; cy = (y0 + y1) / 2 - lay.height / 2
            ink = Image.new('L', lay.size, it.get('col', 30))
            im.paste(ink, (int(cx), int(cy)), lay)
            it['_size'] = size; continue
        if '**' in it['t']:
            segs = it['t'].split('**'); fn = it.get('f', 'serif'); fb = it.get('fb', 'serifb')
            while True:
                fr = ImageFont.truetype(F[fn], size); fbb = ImageFont.truetype(F[fb], size)
                ws = [d.textlength(sg, font=(fbb if i % 2 else fr)) for i, sg in enumerate(segs)]
                if sum(ws) <= W or size <= 8: break
                size -= 1
            x = x0 + pad + (W - sum(ws)) / 2; y = y0 + (H - size) / 2
            for i, sg in enumerate(segs):
                d.text((x, y), sg, font=(fbb if i % 2 else fr), fill=it.get('col', 60)); x += ws[i]
            it['_size'] = size; continue
        while True:
            font = ImageFont.truetype(F[it.get('f', 'serif')], size)
            lines = wrap(d, it['t'], font, W)
            tot = size * lh * (len(lines) - 1) + size
            widest = max(d.textlength(l, font=font) for l in lines)
            if (tot <= H * 1.02 and widest <= W) or size <= 8: break
            size -= 1
        y = y0 + ((H - tot) / 2 if it.get('v', 'c') == 'c' else 0)
        col = it.get('col', 60)
        for l in lines:
            w = d.textlength(l, font=font)
            a = it.get('a', 'c')
            x = x0 + pad + ((W - w) / 2 if a == 'c' else (W - w if a == 'r' else 0))
            asc = font.getbbox('ÁŠg')[1]
            d.text((x, y - asc * 0.0), l, font=font, fill=col, anchor='la')
            y += size * lh
        it['_size'] = size
    im.save(dst)
    return [(it.get('t', '')[:30], it.get('_size')) for it in spec['items'] if 't' in it]

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    print(render(spec, '/home/claude/dumite/img_bg', sys.argv[2]))
