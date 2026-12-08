"""Стр. 161 RO: рекламата на курса от BG стр. 161 (вектор, мащаб 1.033 до пълен bleed), без BG надписите и QR;
сръбски заглавия, SCANEAZĂ-MĂ, бутон и нов векторен QR към курсовата страница на RS фунията с UTM."""
import fitz, qrcode
from weasyprint import HTML
URL = 'https://rodraw.zlatenkluch.eu/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=DRAW_RO'
MM = 72/25.4
src = fitz.open('bg.pdf'); s = fitz.open(); s.insert_pdf(src, from_page=160, to_page=160); p = s[0]
for r in [(0, 0, 434, 130), (308, 551, 384, 566), (233, 569, 385, 600)]:   # заглавие, СКАНИРАЙ МЕ, бутон
    p.add_redact_annot(fitz.Rect(*r), fill=False)
p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=1, text=0)
W, Hh = 158*MM, 220*MM; k = W/p.rect.width; h = p.rect.height*k; y0 = (Hh-h)/2
out = fitz.open(); pg = out.new_page(width=W, height=Hh)
pg.show_pdf_page(fitz.Rect(0, y0, W, y0+h), s, 0)
def m(xpt, ypt): return (xpt*k/MM, (ypt*k+y0)/MM)          # точка от BG стр. -> мм на новата
qx0, qy0 = m(238, 501); qx1, qy1 = m(301, 564)              # бялото поле в BG рамката на QR
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); qr.add_data(URL); qr.make(fit=True)
n = qr.modules_count; Q = (qx1-qx0) - 2.2
rects = ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(qr.modules) for c, v in enumerate(row) if v)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" style="width:{Q:.2f}mm;height:{Q:.2f}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg>'
sx, sy = m(312, 553); bx, by = m(236, 572)
css = f"""@page{{size:158mm 220mm;margin:0}}body{{margin:0}}
.pg{{position:relative;width:158mm;height:220mm}}
.head{{position:absolute;left:8mm;right:8mm;top:13.5mm;text-align:center;font:800 15.5pt/1.16 'Fira Sans';text-transform:uppercase}}
.head .l1{{font-size:23pt}}
.qw{{position:absolute;left:{qx0:.2f}mm;top:{qy0:.2f}mm;width:{qx1-qx0:.2f}mm;height:{qy1-qy0:.2f}mm;background:#fff}}
.qw svg{{position:absolute;left:1.1mm;top:1.1mm}}
.scan{{position:absolute;left:{sx-1:.2f}mm;top:{sy-0.4:.2f}mm;font:400 8.6pt 'Fira Sans';letter-spacing:.16em}}
.cta{{position:absolute;left:{bx:.2f}mm;top:{by:.2f}mm;width:{(382-236)*k/MM:.2f}mm;height:{(597-572)*k/MM:.2f}mm;background:#000;color:#fff;border-radius:2.6mm;
 font:800 11pt/{(597-572)*k/MM:.2f}mm 'Fira Sans';text-align:center;letter-spacing:.01em}}"""
h = f'''<!doctype html><html lang="ro"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg">
<div class="head"><div class="l1">Învață să desenezi</div>pas cu pas<br>cu creionul, acuarela și pastelurile<br>prin sistemul FLOW!</div>
<div class="qw">{svg}</div><div class="scan">SCANEAZĂ-MĂ</div><div class="cta">VEZI CURSUL ONLINE</div></div></body></html>'''
open('out/ad161ro.html', 'w').write(h); HTML('out/ad161ro.html', base_url='.').write_pdf('out/ad161ro_txt.pdf')
t = fitz.open('out/ad161ro_txt.pdf'); pg.show_pdf_page(pg.rect, t, 0)
out.save('out/ad161ro.pdf', deflate=True); print('ok', n, round(k, 3), 'QR', round(Q, 1), 'мм', 'до долния рез', round(220-5-qy1, 1), 'мм')
