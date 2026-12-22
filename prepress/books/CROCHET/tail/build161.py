"""Стр. 161 - реклама на курса (Плетене на една кука за начинаещи): илюстрацията (_raw) + заглавие + векторен QR в белия квадрат + бутон.
python3 build161.py ART URL -> p161.pdf (158×220 мм с наддаване)"""
import sys, qrcode
import numpy as np, cv2
from PIL import Image
from weasyprint import HTML
ART, URL = sys.argv[1], sys.argv[2]
HEAD = 'Научи още повече с онлайн курса към книгата!'
im = Image.open(ART).convert('L'); im.save('art161.png'); W, H = im.size
a = np.array(im)
n, l, st, c = cv2.connectedComponentsWithStats((a > 246).astype(np.uint8))
sq = max([s for s in st[1:] if s[2] > W * .12 and s[3] > W * .12 and s[1] > H * .6 and .8 < s[2] / s[3] < 1.25], key=lambda s: s[4])
PW = 158; PH = PW * H / W; OFF = -(PH - 220)          # режем само от тавана (празната стена)
mm = lambda px: px / W * PW
CX, CY = mm(sq[0] + sq[2] / 2), mm(sq[1] + sq[3] / 2) + OFF; SIDE = mm(min(sq[2], sq[3]))
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, border=0); q.add_data(URL); q.make(fit=True); N = q.modules_count
QR = min(SIDE * .70, 30.0); MOD = QR / N
r = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>' for y, row in enumerate(q.modules) for x, v in enumerate(row) if v)
svg = f'<svg viewBox="0 0 {N} {N}" style="width:{QR:.2f}mm;height:{QR:.2f}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{r}</g></svg>'
css = f"""
@page {{ size: 158mm 220mm; margin: 0; }} body {{ margin: 0; }}
.pg {{ position: relative; width: 158mm; height: 220mm; overflow: hidden; }}
.art {{ position: absolute; left: 0; top: {OFF:.2f}mm; width: {PW}mm; height: {PH:.2f}mm; }}
.head {{ position: absolute; left: 17mm; width: 124mm; top: 15mm; text-align: center; font: 800 17pt/1.18 Inter; text-transform: uppercase; color: #000; }}
.qr {{ position: absolute; left: {CX - QR / 2:.2f}mm; top: {CY - QR / 2:.2f}mm; }}
.scan {{ position: absolute; left: {CX - 25:.2f}mm; width: 50mm; top: {CY + SIDE / 2 + 2.5:.2f}mm; text-align: center; font: 800 8.5pt Inter; letter-spacing: .14em; }}
.cta {{ position: absolute; left: 15mm; top: 190mm; background: #000; color: #fff; border-radius: 3mm; font: 800 12pt Inter; padding: 3mm 6mm; text-transform: uppercase; }}
"""
html = f"""<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg">
<img class="art" src="art161.png"><div class="head">{HEAD}</div><div class="qr">{svg}</div><div class="scan">СКАНИРАЙ МЕ</div>
<div class="cta">Виж онлайн курса</div></div></body></html>"""
open('p161.html', 'w', encoding='utf-8').write(html)
HTML('p161.html', base_url='.').write_pdf('p161.pdf')
print(f'modules={N} module={MOD:.2f}mm qr={QR:.1f}mm square={SIDE:.1f}mm center=({CX:.1f},{CY:.1f}) ppi={W / (PW / 25.4):.0f}')
