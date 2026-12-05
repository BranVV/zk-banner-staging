"""Стр. 159: бонус страница (по т. 18 на процеса) - генерирана илюстрация + текст от RS фунията + векторен QR към бонус папката."""
import qrcode, io, sys
from weasyprint import HTML
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
D = '/home/claude/dumite'; MM = 72 / 25.4
BG = sys.argv[1] if len(sys.argv) > 1 else f'{D}/gen/bonus_bg.png'
URL = 'https://drive.google.com/drive/folders/10VWtK9EtgJyh0bNP-1FIF8tbR8FPgi4k'
K = 'BONUS'
T = '3 digitalna poklona'
P = ('Uz knjigu dobijaš i tri digitalna dodatka: 50 gotovih šablona poruka koje ne zvuče kao spam, '
     'čeklistu kako da svako „ne“ pretvoriš u priliku i audio vodič sa 10-minutnom meditacijom '
     'za samopouzdanje pre svakog važnog razgovora.')
Q = 'Skeniraj QR kod dole desno kamerom telefona i otvori bonuse.'
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); qr.add_data(URL); qr.make(fit=True); n = qr.modules_count
rects = ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(qr.modules) for c, v in enumerate(row) if v)
S = 20  # QR в мм; долният десен ъгъл на QR е на 8 мм от реза (153, 215)
QX, QY = 153 - 8 - S, 215 - 8 - S
html = f"""<html><head><style>
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Regular.ttf'); }}
@font-face {{ font-family: CG; font-weight: 700; src: url('{D}/fonts/CormorantGaramond-Bold.ttf'); }}
@font-face {{ font-family: I; src: url('/usr/share/fonts/opentype/inter/Inter-Regular.otf'); }}
@font-face {{ font-family: I; font-weight: 600; src: url('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'); }}
@font-face {{ font-family: I; font-weight: 700; src: url('/usr/share/fonts/opentype/inter/Inter-Bold.otf'); }}
@page {{ size: 158mm 220mm; margin: 0 }} body {{ margin: 0 }}
.bg {{ position: absolute; left: 0; top: {{TOP}}mm; width: 158mm; }}
.txt {{ position: absolute; left: 17mm; right: 17mm; top: 11mm; text-align: center; color: #000; hyphens: none; }}
.k {{ font: 700 8.5pt I; letter-spacing: .25em; }}
.t {{ font: 700 25pt/1.05 CG; text-transform: uppercase; margin: 1.5mm 0 2.6mm; }}
.d {{ font: 400 11.2pt/1.3 CG; font-variant-numeric: lining-nums; }}
.t {{ font-variant-numeric: lining-nums; }}
.q {{ font: 600 8pt/1.3 I; margin-top: 2.4mm; }}
.tab {{ position: absolute; left: {QX - 5}mm; top: {QY - 5}mm; right: 0; bottom: 0; background: #fff; border-top-left-radius: 4mm; }}
.qr {{ position: absolute; left: {QX}mm; top: {QY}mm; }}
</style></head><body>
<img class="bg" src="{BG}">
<div class="txt"><div class="k">{K}</div><div class="t">{T}</div><div class="d">{P}</div><div class="q">{Q}</div></div>
<div class="tab"></div>
<div class="qr"><svg viewBox="0 0 {n} {n}" style="width:{S}mm;height:{S}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg></div>
</body></html>"""
TOP = float(sys.argv[2]) if len(sys.argv) > 2 else -8.5
pdf = HTML(string=html.replace('{TOP}', str(TOP)), base_url=D).write_pdf()
r = PdfReader(io.BytesIO(pdf)); w = PdfWriter(); pg = w.add_page(r.pages[0])
pg.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM]); pg.bleedbox = pg.mediabox
w.write(f'{D}/out/bonus159.pdf'); print('bonus', n, 'modules', URL)
