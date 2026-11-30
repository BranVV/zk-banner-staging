"""Сменя номерата в илюстрираните схеми (проект 02 и 04), за да отговарят на таблицата за разкрой."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
JOBS = {'image2': [((133, 332), 1), ((445, 395), 2), ((660, 740), 3)],   # 4→1, 3→2, 1→3
        'image9': [((378, 583), 2), ((665, 470), 1)]}                   # 1↔2
SRC = {'bg': 'chk/bak_bg', 'rs': 'chk/bak2_rs', 'ro': 'chk/bak2_ro'}
DST = {'bg': 'out/img2', 'rs': 'out/img2_rs', 'ro': 'out/img2_ro'}

def refine(a, cx, cy, R=50):
    sub = (a[cy - R:cy + R, cx - R:cx + R] < 80).astype(float)
    y, x = np.ogrid[-20:21, -20:21]; disk = (x * x + y * y <= 400).astype(float)
    c = signal.fftconvolve(sub, disk, mode='same'); yy, xx = np.unravel_index(np.argmax(c), c.shape)
    cyy, cxx = cy - R + yy, cx - R + xx
    for r in range(14, 45):
        y2, x2 = np.ogrid[-r:r + 1, -r:r + 1]; ring = (x2 * x2 + y2 * y2 <= r * r) & (x2 * x2 + y2 * y2 > (r - 2) ** 2)
        if (a[cyy - r:cyy + r + 1, cxx - r:cxx + r + 1] < 120)[ring].mean() < 0.5: break
    return cxx, cyy, r - 1

for L in SRC:
    for img, jobs in JOBS.items():
        im = Image.open(f'{SRC[L]}/{img}.png').convert('L'); a = np.array(im); d = ImageDraw.Draw(im)
        for (cx, cy), n in jobs:
            x, y, r = refine(a, cx, cy)
            col = int(np.median(a[y - r // 2:y + r // 2, x - r // 2:x + r // 2][a[y - r // 2:y + r // 2, x - r // 2:x + r // 2] < 100]))
            d.ellipse([x - r + 1, y - r + 1, x + r - 1, y + r - 1], fill=col)
            d.text((x, y + 1), str(n), font=ImageFont.truetype(FB, int(r * 1.15)), fill=255, anchor='mm')
            print(L, img, (x, y, r), '->', n)
        im.save(f'{DST[L]}/{img}.png')
