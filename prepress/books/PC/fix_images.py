"""Еднократни поправки на картинките на Компютърът без страх (след conv_lessons.py, преди build_lessons.py).
Празни квадратчета (липсващ знак в шрифта на генератора) -> нарисуван знак; дълго тире -> късо.
Оригиналите се пазят в out/img_orig."""
import os, shutil
from PIL import Image, ImageDraw
os.makedirs('out/img_orig', exist_ok=True)
TOFU = {'018': [(225, 85, 11, 20, 'bksp')], '031': [(97, 136, 17, 30, 'min')], '032': [(221, 80, 17, 30, 'min'), (691, 80, 17, 30, 'max')],
        '068': [(468, 130, 16, 26, 'arrow'), (1055, 130, 16, 26, 'arrow')], '078': [(335, 130, 16, 26, 'erase'), (1042, 130, 16, 26, 'erase')],
        '080': [(1162, 81, 16, 29, 'full')], '135': [(1132, 130, 16, 26, 'minus')]}
DASH = {'021': [(1001, 68, 41, 6)], '022': [(341, 676, 36, 5), (181, 171, 36, 5)], '114': [(392, 120, 35, 5), (1322, 122, 35, 5)]}
def load(n):
    o = f'out/img_orig/i{n}.png'
    if not os.path.exists(o): shutil.copy(f'out/img/i{n}.png', o)
    return Image.open(o).convert('L')
for n, L in TOFU.items():
    im = load(n); d = ImageDraw.Draw(im); s = 3
    for x, y, w, h, k in L:
        d.rectangle([x - 2, y - 2, x + w + 2, y + h + 2], fill=im.getpixel((x - 4, y + h // 2)))
        cx, cy = x + w / 2, y + h / 2
        if k == 'arrow': d.line([x - 4, cy, x + w + 4, cy], fill=0, width=s); d.line([x + w - 3, cy - 6, x + w + 4, cy], fill=0, width=s); d.line([x + w - 3, cy + 6, x + w + 4, cy], fill=0, width=s)
        if k == 'bksp': d.line([x - 6, cy, x + w + 6, cy], fill=0, width=s); d.line([x - 6, cy, x + 1, cy - 6], fill=0, width=s); d.line([x - 6, cy, x + 1, cy + 6], fill=0, width=s)
        if k == 'min': d.line([x - 3, y + h - 6, x + w + 3, y + h - 6], fill=0, width=s)
        if k == 'max': d.rectangle([x - 3, y + 5, x + w + 3, y + h - 5], outline=0, width=s)
        if k == 'full':
            a, b, c, e = x - 4, y + 4, x + w + 4, y + h - 4
            for px, py, dx, dy in [(a, b, 1, 1), (c, b, -1, 1), (a, e, 1, -1), (c, e, -1, -1)]: d.line([px, py, px + dx * 6, py], fill=0, width=s); d.line([px, py, px, py + dy * 6], fill=0, width=s)
        if k == 'minus': d.line([x, cy + 1, x + w, cy + 1], fill=0, width=s)
    im.save(f'out/img/i{n}.png')
for n, L in DASH.items():
    im = load(n); d = ImageDraw.Draw(im)
    for x, y, w, h in L:
        fg = im.getpixel((x + w // 2, y + h // 2)); bg = im.getpixel((x + w // 2, y - 6))
        d.rectangle([x - 1, y - 1, x + w + 1, y + h], fill=bg); nw = max(10, int(w * .38)); cx = x + w // 2
        d.rectangle([cx - nw // 2, y, cx + nw // 2, y + h - 1], fill=fg)
    im.save(f'out/img/i{n}.png')
print('ok', len(TOFU), 'tofu,', len(DASH), 'dash')
