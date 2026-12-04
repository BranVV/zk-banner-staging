"""Стр. 160 RS: BG илюстрацията + сръбски текст + нов векторен QR (като BG стр. 161)."""
import qrcode
from weasyprint import HTML
URL='https://excelrs.zlatenkluch.eu/word/course-sales-page?utm_source=book&utm_medium=qr&utm_campaign=WORD_RS'
HEAD='Nauči kako da sam praviš uredne Word dokumente i jasne PowerPoint prezentacije, bez sati lutanja!'
qr=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=0);qr.add_data(URL);qr.make(fit=True)
m=qr.modules_count; Q=max(30.0,m*0.62); Q=min(Q,32.0); mod=Q/m
rects=''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r,row in enumerate(qr.modules) for c,v in enumerate(row) if v)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {m} {m}" style="width:{Q}mm;height:{Q}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg>'
QZ=3*mod; BOX=Q+2*QZ; CX,CY=126.2,188.2
css=f"""@page{{size:158mm 220mm;margin:0}}body{{margin:0}}
.pg{{position:relative;width:158mm;height:220mm;overflow:hidden}}
.art{{position:absolute;left:0;top:-3.7mm;width:158mm;height:227.4mm}}
.head{{position:absolute;left:41mm;width:72mm;top:21mm;text-align:center;background:rgba(255,255,255,.86);border-radius:3mm;padding:2.6mm 3mm;
 font:400 15pt/1.18 Anton;text-transform:uppercase;color:#000;letter-spacing:.01em}}
.qrbox{{position:absolute;left:{CX-BOX/2:.2f}mm;top:{CY-BOX/2:.2f}mm;width:{BOX:.2f}mm;height:{BOX:.2f}mm;background:#fff}}
.qrbox svg{{position:absolute;left:{QZ:.2f}mm;top:{QZ:.2f}mm}}
.scan{{position:absolute;left:{CX-25:.2f}mm;width:50mm;top:{CY-BOX/2-8.5:.2f}mm;text-align:center;font:600 9pt "Fira Sans";letter-spacing:.14em;color:#000}}
.scan span{{background:#fff;border-radius:1.5mm;padding:.6mm 2.2mm}}
.cta{{position:absolute;left:21mm;top:195mm;background:#000;color:#fff;border-radius:3mm;font:800 10.5pt "Fira Sans";padding:2.6mm 5mm;text-transform:uppercase}}"""
h=f'<!doctype html><html lang="sr"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg"><img class="art" src="ad_bg.png"><div class="head">{HEAD}</div><div class="scan"><span>SKENIRAJ ME</span></div><div class="qrbox">{svg}</div><div class="cta">Pogledaj onlajn kurs</div></div></body></html>'
open('out/ad160.html','w').write(h); HTML('out/ad160.html',base_url='.').write_pdf('out/ad160.pdf'); print('ok',m,round(mod,2))
