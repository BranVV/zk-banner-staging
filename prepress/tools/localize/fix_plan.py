"""Прерисува конкретни редове в плановете за разкрой (image30, image61) за RS и RO.
Работи върху преведените картинки; кутиите и шрифтовете са от BG оригинала."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from imgtr import FB, FR, colors, fit_size

HDR_BG = 'Плоскости: примерен формат 2440х1220 мм | Срез: 3 мм | Поле от ръба: 10 мм'
HDR = {'rs': 'Ploče: okvirni format 2440×1220 mm | Rez: 3 mm | Rastojanje od ivice: 10 mm',
       'ro': 'Plăci: format orientativ 2440×1220 mm | Tăietură: 3 mm | Margine de la cant: 10 mm'}
LET_BG = 'Летви 20×20 мм · заготовка 2440 мм'
LET = {'rs': 'Letve 20×20 mm · komad 2440 mm', 'ro': 'Șipci 20×20 mm · bucată 2440 mm'}
MAT = {'rs': 'ploča', 'ro': 'panou'}

# (картинка, кутия, шрифт, BG текст, ключ) ; ключ: 'hdr', 'let', 'mat'
JOBS = []
for img in ('image30', 'image61'):
    JOBS.append((img, (122, 396, 1300, 430), FR, HDR_BG, 'hdr'))
JOBS.append(('image30', (150, 1640, 900, 1675), FB, LET_BG, 'let'))
for y in (2341, 2408, 2476, 2611, 2678):
    JOBS.append(('image30', (1784, y - 8, 1976, y + 22), FR, 'плоскост', 'mat'))
for y in (2341, 2408, 2543, 2611, 2678, 2746):
    JOBS.append(('image61', (1784, y - 8, 1976, y + 22), FR, 'плоскост', 'mat'))


def text_for(key, L):
    return {'hdr': HDR, 'let': LET, 'mat': MAT}[key][L]


def main():
    src = {}
    for img, box, font, bgt, key in JOBS:
        if img not in src:
            src[img] = np.array(Image.open(f'imgsrc/{img}.png').convert('L'))
    for L in ('rs', 'ro'):
        ims = {}
        for img, box, font, bgt, key in JOBS:
            if img not in ims:
                ims[img] = Image.open(f'out/img2_{L}/{img}.png').convert('L')
            im = ims[img]
            a = src[img]
            bg, fg = colors(a, box)
            x0, y0, x1, y1 = box
            # височина на мастилото в оригинала -> размер
            inner = a[y0:y1, x0:x1]
            rows = np.where((np.abs(inner.astype(int) - bg) > 70).any(1))[0]
            cols = np.where((np.abs(inner.astype(int) - bg) > 70).any(0))[0]
            ty0, ty1 = y0 + rows[0], y0 + rows[-1] + 1
            tx0 = x0 + cols[0]
            s = fit_size(font, bgt, ty1 - ty0)
            if key == 'mat':
                s = 21
                im.paste(Image.fromarray(a[y0:y1+1, 1976:2000]), (1976, y0))
            t = text_for(key, L)
            f = ImageFont.truetype(font, s)
            maxw = x1 - tx0 - 4
            while f.getlength(t) > maxw and s > 8:
                s -= 1
                f = ImageFont.truetype(font, s)
            d = ImageDraw.Draw(im)
            d.rectangle([x0, y0, x1, y1], fill=bg)
            # подравняване по основната линия на оригинала
            fb = ImageFont.truetype(font, s)
            asc = fb.getbbox(bgt)[3]  # дъно на буквите без опашки ~ основна линия
            bb_t = fb.getbbox(t)
            d.text((tx0, ty1 - asc), t, font=fb, fill=fg)
        for img, im in ims.items():
            im.save(f'out/img2_{L}/{img}.png')
            print('fixed', L, img)


if __name__ == '__main__':
    main()
