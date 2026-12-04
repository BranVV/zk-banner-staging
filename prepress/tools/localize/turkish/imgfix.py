"""Сменя българските надписи в 6-те картинки на Турски за начинаещи с RS/RO.
python3 imgfix.py  -> img_rs/, img_ro/ (всички 26 картинки; 6 с подменен текст) + /tmp/fx_*.png за преглед"""
import os, shutil, numpy as np
from PIL import Image, ImageDraw, ImageFont
CR = '/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Regular.ttf'
CB = '/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf'
IR = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'
IM = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
DJ = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
# (approx box x0,y0,x1,y1), mode d=тъмен текст / l=светъл, font, maxw, RS, RO
J = {
 'i-030-004': [
  ((160, 205, 318, 268), 'd', CR, 200, '(Šta?)', '(Ce?)'),
  ((430, 145, 575, 195), 'd', CR, 190, '(Gde?)', '(Unde?)'),
  ((745, 207, 875, 255), 'd', CR, 190, '(Kada?)', '(Când?)'),
  ((122, 408, 270, 462), 'd', CR, 190, '(Zašto?)', '(De ce?)'),
  ((772, 420, 898, 470), 'd', CR, 180, '(Ko?)', '(Cine?)'),
  ((185, 615, 312, 665), 'd', CR, 180, '(Kako?)', '(Cum?)'),
  ((738, 622, 904, 682), 'd', CR, 210, '(Koliko?)', '(Cât?)'),
  ((822, 803, 912, 843), 'd', CR, 130, '(Da.)', '(Da.)'),
  ((840, 945, 920, 985), 'd', CR, 130, '(Ne.)', '(Nu.)'),
  ((800, 1087, 970, 1125), 'd', CR, 160, '(Evo ovako...)', '(Uite așa...)'),
  ((820, 1227, 962, 1267), 'd', CR, 140, '(Ne znam.)', '(Nu știu.)'),
 ],
 'i-110-018': [
  ((338, 78, 498, 118), 'd', CR, 200, '(Hvala!)', '(Mulțumesc!)'),
  ((586, 66, 680, 108), 'd', CR, 160, '(Molim!)', '(Vă rog!)'),
  ((822, 92, 894, 132), 'd', CR, 120, '(Da.)', '(Da.)'),
  ((63, 305, 133, 344), 'd', CR, 110, '(Ne.)', '(Nu.)'),
  ((286, 300, 425, 340), 'd', CR, 175, '(Izvinite!)', '(Scuzați!)'),
  ((563, 292, 667, 335), 'd', CR, 150, '(Gde?)', '(Unde?)'),
  ((765, 308, 968, 345), 'd', CR, 215, '(Koliko košta?)', '(Cât costă?)'),
  ((68, 492, 262, 556), 'd', CR, 205, '(Možete li da mi\npomognete?)', '(Mă puteți\najuta?)'),
  ((412, 518, 545, 558), 'd', CR, 190, '(Kako ste?)', '(Ce mai faceți?)'),
  ((713, 512, 985, 553), 'd', CR, 275, '(Dobro sam, hvala.)', '(Bine, mulțumesc.)'),
  ((751, 734, 980, 774), 'd', CR, 230, '(Gde je toalet?)', '(Unde e toaleta?)'),
  ((757, 903, 995, 936), 'd', CR, 222, '(Možete li da ponovite?)', '(Puteți repeta?)'),
 ],
 'i-042-006': [
  ((735, 233, 820, 268), 'l', DJ, 200, '(Prtljag)', '(Bagaje)'),
  ((736, 329, 935, 366), 'l', DJ, 215, '(Pasoška kontrola)', '(Control pașapoarte)'),
  ((737, 436, 862, 472), 'l', DJ, 200, '(Carina)', '(Vamă)'),
  ((740, 543, 832, 578), 'l', DJ, 200, '(Izlaz)', '(Ieșire)'),
 ],
 'i-054-008': [
  ((426, 504, 490, 534), 'l', DJ, 180, '(Supe)', '(Supe)'),
  ((428, 568, 576, 598), 'l', DJ, 180, '(Glavna jela)', '(Feluri principale)'),
  ((430, 631, 510, 660), 'l', DJ, 180, '(Salate)', '(Salate)'),
  ((433, 700, 527, 730), 'l', DJ, 180, '(Deserti)', '(Deserturi)'),
  ((436, 766, 530, 796), 'l', DJ, 180, '(Pića)', '(Băuturi)'),
 ],
 'i-076-012': [
  ((494, 114, 650, 154), 'd', IR, 175, "Sırbistan'dan", "Romanya'dan"),
 ],
 'i-102-017': [
  ((540, 160, 580, 192), 'd', CR, 60, '(ja)', '(eu)'),
  ((540, 192, 584, 222), 'd', CR, 60, '(ti)', '(tu)'),
  ((540, 218, 628, 246), 'd', CR, 88, '(on/ona/ono)', '(el/ea)'),
  ((540, 248, 594, 280), 'd', CR, 70, '(mi)', '(noi)'),
  ((540, 280, 594, 310), 'd', CR, 70, '(vi)', '(voi)'),
  ((542, 310, 594, 340), 'd', CR, 70, '(oni)', '(ei)'),
 ],
}


SIZE = {'i-030-004': 34, 'i-110-018': 30, 'i-042-006': 21, 'i-054-008': 18, 'i-076-012': 23, 'i-102-017': 22}


def fix(name, lang):
    im = Image.open(f'img/{name}.png').convert('L'); a = np.array(im)
    dr = ImageDraw.Draw(im)
    for (x0, y0, x1, y1), mode, font, maxw, rs, ro in J[name]:
        txt = rs if lang == 'rs' else ro
        reg = a[y0:y1, x0:x1].astype(int)
        bg = int(np.median(reg))
        ink = (reg < bg - 70) if mode == 'd' else (reg > bg + 70)
        import cv2
        P = 25; X0, Y0, X1, Y1 = max(0, x0 - P), max(0, y0 - P), min(a.shape[1], x1 + P), min(a.shape[0], y1 + P)
        R = a[Y0:Y1, X0:X1].astype(int)
        INK = ((R < bg - 70) if mode == 'd' else (R > bg + 70)).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(INK, 8)
        mask = np.zeros_like(INK); bx = []
        for i in range(1, n):
            cx, cy = cen[i][0] + X0, cen[i][1] + Y0
            w, h = st[i][2], st[i][3]
            if x0 <= cx <= x1 and y0 <= cy <= y1 and w < (x1 - x0) * 1.3 and h < (y1 - y0) * 1.3:
                mask[lab == i] = 1; bx.append((st[i][0] + X0, st[i][1] + Y0, st[i][0] + w + X0, st[i][1] + h + Y0))
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        R2 = np.array(im)[Y0:Y1, X0:X1]; R2[mask > 0] = bg; im.paste(Image.fromarray(R2), (X0, Y0)); dr = ImageDraw.Draw(im)
        tx0, ty0 = min(b[0] for b in bx), min(b[1] for b in bx); tx1, ty1 = max(b[2] for b in bx), max(b[3] for b in bx)
        col = int(np.percentile(reg[ink], 30 if mode == 'd' else 70))
        lines = txt.split('\n')
        size = SIZE.get(name, 30)
        while True:
            f = ImageFont.truetype(font, size)
            wmax = max(dr.textlength(l, font=f) for l in lines)
            if wmax <= maxw or size < 8: break
            size -= 1
        cy = (ty0 + ty1) / 2; lh = size * 1.12
        left = name in ('i-042-006', 'i-054-008', 'i-076-012', 'i-102-017')
        for k, l in enumerate(lines):
            y = cy + (k - (len(lines) - 1) / 2) * lh
            if left: dr.text((tx0, y), l, font=f, fill=col, anchor='lm')
            else: dr.text(((tx0 + tx1) / 2, y), l, font=f, fill=col, anchor='mm')
    return im


for lang in ('rs', 'ro'):
    os.makedirs(f'img_{lang}', exist_ok=True)
    for f in os.listdir('img'):
        shutil.copy(f'img/{f}', f'img_{lang}/{f}')
    for n in J:
        fix(n, lang).save(f'img_{lang}/{n}.png')
for n in J:
    a, b = Image.open(f'img_rs/{n}.png'), Image.open(f'img_ro/{n}.png')
    s = Image.new('L', (a.width * 2 + 10, a.height), 255); s.paste(a, (0, 0)); s.paste(b, (a.width + 10, 0)); s.save(f'/tmp/fx_{n}.png')
print('ok')
