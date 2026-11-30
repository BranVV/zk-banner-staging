"""Прерисува легендата на image42 (размери на масата) за RS и RO върху чист BG фон."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imgtr import FB, FR

T = {
 'rs': {'A': 'Noge: 45 × 45 mm', 'B': '(4 kom., duž.: 496 mm)', 'C': 'Pojasevi: 230 mm',
        'D': '(4 kom., šir.: 75 mm, deb.: 18 mm)',
        'E': [('Dub.:', 1), (' 500 mm', 0), ('     Ram:', 1), (' 320 × 320 mm', 0), ('     Materijal:', 1), (' 24 mm / 18 mm / 45 × 45 mm', 0)]},
 'ro': {'A': 'Picioare: 45 × 45 mm', 'B': '(4 buc., lung.: 496 mm)', 'C': 'Brâuri: 230 mm',
        'D': '(4 buc., lăț.: 75 mm, gros.: 18 mm)',
        'E': [('Adânc.:', 1), (' 500 mm', 0), ('     Ramă:', 1), (' 320 × 320 mm', 0), ('     Material:', 1), (' 24 mm / 18 mm / 45 × 45 mm', 0)]},
}
# кутии за изтриване (x0,y0,x1,y1) и основна линия / начало / макс. ширина
BOX = {'A': (640, 750, 885, 777), 'B': (640, 780, 885, 812), 'C': (1076, 750, 1410, 777),
       'D': (1076, 780, 1410, 812), 'E': (555, 868, 1410, 912)}
POS = {'A': (645, 771, 270, True, 22), 'B': (645, 802, 240, False, 19), 'C': (1081, 771, 327, True, 22),
       'D': (1081, 802, 327, False, 19), 'E': (560, 899, 846, None, 19)}

src = Image.open('imgsrc/image42.png').convert('L')
a = np.array(src)
for L in ('rs', 'ro'):
    im = Image.open(f'out/img2_{L}/image42.png').convert('L')
    # чист фон от оригинала за цялата зона (връща и иконката), после трием текста
    im.paste(src.crop((540, 740, 1448, 920)), (540, 740))
    d = ImageDraw.Draw(im)
    for k, (x0, y0, x1, y1) in BOX.items():
        bg = int(np.median(a[y0 - 3, x0:x1]))
        d.rectangle([x0, y0, x1, y1], fill=bg)
    for k, (x, base, maxw, bold, s) in POS.items():
        t = T[L][k]
        segs = t if isinstance(t, list) else [(t, bold)]
        while True:
            fonts = [ImageFont.truetype(FB if b else FR, s) for _, b in segs]
            w = sum(f.getlength(tx) for (tx, _), f in zip(segs, fonts))
            if w <= maxw or s <= 12: break
            s -= 1
        cx = x
        for (tx, b), f in zip(segs, fonts):
            d.text((cx, base), tx, font=f, fill=38 if b else 55, anchor='ls')
            cx += f.getlength(tx)
    im.save(f'out/img2_{L}/image42.png')
    im.crop((540, 740, 1448, 920)).save(f'chk/c42_{L}.png')
    print('ok', L)
