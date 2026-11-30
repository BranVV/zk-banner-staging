import numpy as np
from PIL import Image, ImageDraw, ImageFont
F = '/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
JOB = [((1282, 528, 1381, 556), '180 мм', {'rs': '180 mm', 'ro': '180 mm'}, 1400),
       ((1316, 338, 1421, 366), 'Ø28 мм', {'rs': 'Ø28 mm', 'ro': 'Ø28 mm'}, 1428),
       ((975, 771, 1167, 801), 'Дълб.: 240 мм', {'rs': 'Dub.: 240 mm', 'ro': 'Adânc.: 240 mm'}, 1200),
       ((1215, 772, 1652, 803), 'Материал: 18 мм; покрив: 24 мм', {'rs': 'Materijal: 18 mm; krov: 24 mm', 'ro': 'Material: 18 mm; acoperiș: 24 mm'}, 1662)]
BAR = {'rs': 28, 'ro': 25}
import sys
src = np.array(Image.open('chk/bak_bg/image9.png').convert('L'))
for L in ('rs', 'ro'):
    im = Image.open(f'out/img2_{L}/image9.png').convert('L'); a = np.array(im); d = ImageDraw.Draw(im)
    im.paste(Image.fromarray(src[750:820, 1655:1733]), (1655, 750))
    barS = None
    for (x0, y0, x1, y1), bgt, tr, xmax in JOB:
        ring = np.concatenate([src[y0 - 5, x0:x1], src[y1 + 5, x0:x1]])
        bg = int(np.median(ring))
        ink = src[y0:y1, x0:x1] < bg - 80
        rows = np.where(ink.any(1))[0]; top, bot = y0 + rows[0], y0 + rows[-1]
        fg = int(np.percentile(src[y0:y1, x0:x1][ink], 10))
        # размер по височината на цифрите в оригинала
        s = 10
        while True:
            f = ImageFont.truetype(F, s + 1); b = f.getbbox('0')
            if b[3] - b[1] > (bot - top) * 0.92: break
            s += 1
        t = tr[L]
        if y0 > 760: s = min(s, BAR[L])
        f = ImageFont.truetype(F, s)
        while x0 + f.getlength(t) > xmax and s > 10:
            s -= 1; f = ImageFont.truetype(F, s)
        if y0 > 760:
            barS = s if barS is None else min(barS, s)
        # изтриване - с фона на преведеното изображение
        d.rectangle([x0 - 4, y0 - 3, max(x1, xmax) + 2 if xmax - x1 < 60 else x1 + 40, y1 + 3], fill=bg)
        d.text((x0, bot), t, font=f, fill=fg, anchor='ls')
    # уравняваме размера на двата текста в долната лента
    for (x0, y0, x1, y1), bgt, tr, xmax in JOB[2:]:
        pass
    im.save(f'out/img2_{L}/image9.png')
    print('ok', L)
