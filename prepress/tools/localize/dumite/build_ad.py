"""Стр. 160 (последна): рекламата на курса на сръбски - преведената картинка + нов векторен QR с UTM + „SKENIRAJ ME“ + бутон."""
import qrcode, io
from weasyprint import HTML
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
D = '/home/claude/dumite'; MM = 72 / 25.4
URL = 'https://wordsrs.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=DUMITE_RS'
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); qr.add_data(URL); qr.make(fit=True); n = qr.modules_count
rects = ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(qr.modules) for c, v in enumerate(row) if v)
S = 19.6; CX, CY = 134.2, 197.1
html = f"""<html><head><style>
@font-face {{ font-family: N; src: url('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf'); }}
@font-face {{ font-family: NB; src: url('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Bold.ttf'); }}
@page {{ size: 158mm 220mm; margin: 0 }} body {{ margin: 0 }}
.bg {{ position: absolute; left: 0; top: -3.6mm; width: 158mm; }}
.q {{ position: absolute; left: {CX - S / 2 - 1:.2f}mm; top: {CY - S / 2 - 1:.2f}mm; background: #fff; padding: 1mm; }}
.lab {{ position: absolute; left: {CX - 20:.2f}mm; width: 40mm; top: 179.2mm; text-align: center; font: 9.5pt N; letter-spacing: 1.3pt; color: #000; }}
.btn {{ position: absolute; left: 50.4mm; top: 200.6mm; width: 52.7mm; height: 9.4mm; border-radius: 2.6mm; background: #1c1c1c;
        color: #fff; font: 11.5pt NB; text-align: center; line-height: 9.4mm; letter-spacing: .2pt; }}
</style></head><body>
<img class="bg" src="{D}/img_rs/i-020.png">
<div class="lab">SKENIRAJ ME</div>
<div class="q"><svg viewBox="0 0 {n} {n}" style="width:{S}mm;height:{S}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg></div>
<div class="btn">POGLEDAJ ONLAJN KURS</div>
</body></html>"""
pdf = HTML(string=html, base_url=D).write_pdf()
r = PdfReader(io.BytesIO(pdf)); w = PdfWriter(); pg = w.add_page(r.pages[0])
pg.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM]); pg.bleedbox = pg.mediabox
w.write(f'{D}/out/ad160.pdf'); print('ad', n, 'modules', URL)
