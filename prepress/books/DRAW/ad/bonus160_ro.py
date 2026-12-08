"""Стр. 160 RO: бонус - генерираната илюстрация (zk-banner-staging BG/DRAW/2026-12-04-bonus159) + каре + QR към Bonuses + бутон."""
import qrcode, numpy as np, cv2
from PIL import Image, ImageFilter
from weasyprint import HTML
URL = 'https://drive.google.com/drive/folders/1iS_v7hEHESc9pkqgYzWT_RdwutdKS5Wu'
im = np.array(Image.open('bonus_raw.png').convert('L'))
H, W = im.shape
# махаме празните скоби за QR (долу вдясно) и сивата лента за бутон (долу вляво) - на тяхно място са бял фон
m = np.zeros_like(im)
reg = im[1205:1420, 780:1005]; m[1205:1420, 780:1005] = (reg < 150).astype(np.uint8)*255
m = cv2.dilate(m, np.ones((7, 7), np.uint8))
band = np.zeros_like(im); band[1370:1480, 30:575] = 255
im = cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA)
im[band > 0] = np.maximum(im[band > 0], 0); im = np.where(band > 0, 255, im).astype(np.uint8)
big = Image.fromarray(im).resize((W*2, H*2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 40, 2))
big.save('bonus_art.png')
qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0); qr.add_data(URL); qr.make(fit=True)
n = qr.modules_count; Q = 25.0
rects = ''.join(f'<rect x="{c}" y="{r}" width="1.02" height="1.02"/>' for r, row in enumerate(qr.modules) for c, v in enumerate(row) if v)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n} {n}" style="width:{Q}mm;height:{Q}mm;display:block" shape-rendering="crispEdges"><g fill="#000">{rects}</g></svg>'
QZ = 3*Q/n; BOX = Q + 2*QZ; CX, CY = 130.0, 183.0      # QR: на 9 мм от десния и 18 мм от долния рез
css = f"""@page{{size:158mm 220mm;margin:0}}body{{margin:0}}
.pg{{position:relative;width:158mm;height:220mm;overflow:hidden}}
.art{{position:absolute;left:0;top:-9mm;width:158mm;height:237mm}}
.card{{position:absolute;left:14mm;top:17mm;width:84mm;background:rgba(255,255,255,.92);border:.8pt solid #000;border-radius:3mm;padding:3.5mm 4.5mm 4mm}}
.lab{{display:inline-block;background:#000;color:#fff;font:800 9pt 'Fira Sans';letter-spacing:.16em;padding:.8mm 2.6mm;border-radius:1.2mm}}
.h{{font:800 19pt/1.1 'Fira Sans';margin:2.4mm 0 1.6mm;text-transform:uppercase}}
.t{{font:400 10pt/1.35 'Fira Sans'}}
.qrbox{{position:absolute;left:{CX-BOX/2:.2f}mm;top:{CY-BOX/2:.2f}mm;width:{BOX:.2f}mm;height:{BOX:.2f}mm;background:#fff;border-radius:1.5mm}}
.qrbox svg{{position:absolute;left:{QZ:.2f}mm;top:{QZ:.2f}mm}}
.scan{{position:absolute;left:{CX-25:.2f}mm;width:50mm;top:{CY+BOX/2+1.5:.2f}mm;text-align:center;font:400 8.5pt 'Fira Sans';letter-spacing:.18em}}
.scan span{{background:#fff;padding:.4mm 1.8mm;border-radius:1mm}}
.cta{{position:absolute;left:14mm;top:188mm;background:#000;color:#fff;border-radius:3mm;font:800 11pt 'Fira Sans';padding:2.8mm 6mm;letter-spacing:.02em}}"""
h = f'''<!doctype html><html lang="ro"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg">
<img class="art" src="bonus_art.png">
<div class="card"><span class="lab">BONUS</span><div class="h">Încă 31 de exerciții în PDF</div>
<div class="t">Exercițiile de la 45 la 75, plus „Dicționarul liniilor”, „Plan de desen pe 30 de zile” și mini ghidul „Secretele umbrei”. Scanează codul și descarcă-le gratuit.</div></div>
<div class="qrbox">{svg}</div><div class="scan"><span>SCANEAZĂ-MĂ</span></div>
<div class="cta">DESCARCĂ BONUSURILE</div></div></body></html>'''
open('out/bonus160ro.html', 'w').write(h); HTML('out/bonus160ro.html', base_url='.').write_pdf('out/bonus160ro.pdf'); print('ok', n)
