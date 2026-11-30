"""Етикетът „СТРАНИЦА / СТОЙКА“ в схемите с рафтоносачи: изтрива целия ред и го рисува наново."""
import glob, os, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
from ocrlines import ocr
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TR = {'rs': 'STRANICA / VERTIKALA', 'ro': 'LATERALĂ / MONTANT'}
for f in sorted(glob.glob('imgsrc/*.png')):
    im = Image.open(f).convert('L'); big = im.resize((im.width * 2, im.height * 2)); big.save('/tmp/st.png')
    rows = [dict(r, left=r['left'] / 2, top=r['top'] / 2, width=r['width'] / 2, height=r['height'] / 2) for r in ocr('/tmp/st.png')]
    s = [r for r in rows if r['text'].startswith('СТРАНИ')]; t = [r for r in rows if 'СТОЙКА' in r['text']]
    if s and t and abs(s[0]['top'] - t[0]['top']) > 10: continue
    if not (s and t): continue
    s, t = s[0], t[0]
    y0 = int(min(s['top'], t['top'])) - 3; y1 = int(max(s['top'] + s['height'], t['top'] + t['height'])) + 3
    x0 = int(s['left']) - 4; x1 = int(t['left'] + t['width']) + 4
    a = np.array(im); row = a[y0:y1]
    # разширяваме наляво докато има тъмен текст
    while x0 > 2 and (row[:, x0 - 1] < 120).any(): x0 -= 1
    h = int(max(s['height'], t['height']))
    for L in ('rs', 'ro'):
        dst = f'out/img2_{L}/' + os.path.basename(f)
        o = Image.open(dst).convert('L'); d = ImageDraw.Draw(o)
        bg = int(np.median(np.array(o)[y0 - 6:y0 - 2, x0:x1])); d.rectangle((x0, y0, x1, y1), fill=bg)
        fnt = ImageFont.truetype(FB, 10)
        for sz in range(10, 60):
            ff = ImageFont.truetype(FB, sz); bb = ff.getbbox('STRANICA')
            if bb[3] - bb[1] > h * 0.95: break
            fnt = ff
        d.text((x0 + 2, (y0 + y1) / 2), TR[L], font=fnt, fill=50, anchor='lm'); o.save(dst)
    print('fixed', f)
