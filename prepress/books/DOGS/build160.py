"""Стр. 160 - бонуси (Щастливо куче, щастлив стопанин): илюстрацията (_raw) + каре с трите бонуса + векторен QR към бонус папката + бутон.
python3 build160.py ART BONUS_URL -> p160.pdf (158×220 мм с наддаване)"""
import os, sys, qrcode
import numpy as np, cv2
from PIL import Image
from weasyprint import HTML
ART, URL = sys.argv[1], sys.argv[2]
im = Image.open(ART).convert('L'); im.save('art160.png'); W, H = im.size
a = np.array(im)
n, l, st, c = cv2.connectedComponentsWithStats((a > 246).astype(np.uint8))
sq = max([s for s in st[1:] if s[2] > W * .12 and s[3] > W * .12 and s[1] > H * .6 and .8 < s[2] / s[3] < 1.25], key=lambda s: s[4])
PW = 158; PH = PW * H / W; OFF = -4                      # режем от дъното: горе остава място за карето над главата
mm = lambda px: px / W * PW
CX, CY = mm(sq[0] + sq[2] / 2), mm(sq[1] + sq[3] / 2) + OFF; SIDE = mm(min(sq[2], sq[3]))
q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); q.add_data(URL); q.make(fit=True); N = q.modules_count
QR = min(SIDE * float(os.environ.get('QRK', '.70')), 30.0)
r = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>' for y, row in enumerate(q.modules) for x, v in enumerate(row) if v)
svg = f'<svg viewBox="0 0 {N} {N}" style="width:{QR:.2f}mm;height:{QR:.2f}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{r}</g></svg>'
css = f"""
@page {{ size: 158mm 220mm; margin: 0; }} body {{ margin: 0; }}
.pg {{ position: relative; width: 158mm; height: 220mm; overflow: hidden; }}
.art {{ position: absolute; left: 0; top: {OFF:.2f}mm; width: {PW}mm; height: {PH:.2f}mm; }}
.card {{ position: absolute; left: 12mm; top: 12mm; width: 74mm; background: rgba(255,255,255,.95); border: .4mm solid #000;
  border-radius: 3mm; padding: 3.2mm 4.5mm 3.4mm; font-family: Inter; }}
.k {{ font: 700 7.5pt Inter; letter-spacing: .2em; }} .t {{ font: 800 18pt/1.04 Inter; margin: 1.4mm 0 2mm; }}
.li {{ font: 600 8.6pt/1.3 Inter; padding-left: 3.4mm; position: relative; margin-bottom: .6mm; }}
.li::before {{ content: ''; position: absolute; left: 0; top: 1.5mm; width: 1.6mm; height: 1.6mm; background: #000; }}
.qr {{ position: absolute; left: {CX - QR / 2:.2f}mm; top: {CY - QR / 2:.2f}mm; }}
.scan {{ position: absolute; left: {CX - 25:.2f}mm; width: 50mm; top: {CY - SIDE / 2 - 6.5:.2f}mm; text-align: center; font: 800 8.5pt Inter; letter-spacing: .14em; }} .scan span {{ background: #fff; border-radius: 1.5mm; padding: .5mm 2mm; }}
.cta {{ position: absolute; left: 15mm; top: 190mm; background: #000; color: #fff; border-radius: 3mm; font: 800 12pt Inter; padding: 3mm 6mm; }}
"""
html = f"""<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg">
<img class="art" src="art160.png">
<div class="card"><div class="k">БОНУСИ</div><div class="t">3 подаръка в PDF</div>
<div class="li">Първите 7 дни с новото кученце</div><div class="li">Разходка без дърпане: 10 минути тренировка с каишката</div><div class="li">Игри за умно и спокойно куче: 15 игри по 10 минути на ден</div></div>
<div class="qr">{svg}</div><div class="scan"><span>СКАНИРАЙ МЕ</span></div><div class="cta">ОТВОРИ PDF БОНУСИТЕ</div></div></body></html>"""
open('p160.html', 'w', encoding='utf-8').write(html)
HTML('p160.html', base_url='.').write_pdf('p160.pdf')
print(f'modules={N} qr={QR:.1f}mm square={SIDE:.1f}mm center=({CX:.1f},{CY:.1f}) bottom_cut={PH - 220:.1f}mm')
