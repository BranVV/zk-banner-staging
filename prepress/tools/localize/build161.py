"""Стр. 161: старата рекламна страница (вектор, 1:1) центрирана на 158x220 + нов векторен QR с UTM на мястото на стария."""
import sys, qrcode, io
from pypdf import PdfReader, PdfWriter, Transformation
from pypdf.generic import RectangleObject
from weasyprint import HTML
MM = 72 / 25.4
CFG = {'rs': ('old/Mebeli_SR_PRINT.pdf', 158, 'https://rsmebeli.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=MEBELI_RS', (2196, 3394, 2978, 4176)),
       'ro': ('old/Mebeli_RO_PRINT.pdf', 160, 'https://mobilier.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=MEBELI_RO', (2188, 3398, 2968, 4179))}
L = sys.argv[1]
src, idx, url, (px0, py0, px1, py1) = CFG[L]
k = 25.4 / 600
x, y, side = px0 * k + 5, py0 * k + 5, max(px1 - px0, py1 - py0) * k  # мм върху 158x220
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); qr.add_data(url); qr.make(fit=True); n = qr.modules_count
rects = ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(qr.modules) for c, v in enumerate(row) if v)
pad = 1.6
html = f"""<html><head><style>@page{{size:158mm 220mm;margin:0}}body{{margin:0}}
.q{{position:absolute;left:{x-pad:.2f}mm;top:{y-pad:.2f}mm;background:#fff;padding:{pad}mm}}</style></head><body>
<div class="q"><svg viewBox="0 0 {n} {n}" style="width:{side:.2f}mm;height:{side:.2f}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg></div></body></html>"""
ov = PdfReader(io.BytesIO(HTML(string=html).write_pdf())).pages[0]
old = PdfReader(src).pages[idx]
w = PdfWriter(); pg = w.add_blank_page(158 * MM, 220 * MM)
pg.merge_transformed_page(old, Transformation().translate(5 * MM, 5 * MM))
pg.merge_page(ov)
pg.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM]); pg.bleedbox = pg.mediabox
w.write(f'ad161_{L}.pdf'); print(L, n, 'modules', round(side, 2), 'mm', url)
