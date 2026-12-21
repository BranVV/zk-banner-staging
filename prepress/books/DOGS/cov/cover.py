"""Корица BG „Щастливо куче, щастлив стопанин“: 315x220 мм (5 + 148 гръб-задна + 9 гръб + 148 лице + 5), CMYK.
Фон: bg_cmyk.jpg (артът на тестовата корица без текст, OpenAI, 2x Lanczos). Текстът е вектор (WeasyPrint), после to_cmyk.py.
python3 cover.py -> out/Cover_DOGS_BG_print_5mm_bleed.pdf"""
import fitz, subprocess, os
from weasyprint import HTML
os.makedirs('out', exist_ok=True)
OR = 'rgb(242,140,40)'; TE = 'rgb(15,76,76)'
F = ''.join(f'@font-face{{font-family:OSC;font-weight:{w};src:url(fonts/OSC-{n}.ttf)}}' for n, w in [('Light', 300), ('Regular', 400), ('Bold', 700), ('ExtraBold', 800)])
S = 'fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
SO = f'fill="none" stroke="{OR}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
PAW = f'<svg viewBox="0 0 24 24"><g fill="{OR}"><ellipse cx="12" cy="16" rx="4.8" ry="4"/><circle cx="5.4" cy="10.4" r="2.1"/><circle cx="9.2" cy="5.8" r="2.1"/><circle cx="14.8" cy="5.8" r="2.1"/><circle cx="18.6" cy="10.4" r="2.1"/></g></svg>'
ICONS = [  # повод, обувка, лай (балон), дом
    f'<svg viewBox="0 0 32 32"><circle cx="11" cy="12" r="7.5" {S}/><circle cx="11" cy="12" r="5" {S}/><path d="M17 17l6 6 M21.5 21.5l3-1 M23 23l-1 3" {S}/><circle cx="25" cy="25" r="2" {S}/></svg>',
    f'<svg viewBox="0 0 32 32"><path d="M3 22c0-3 1-6 3-8l3 2 3-3 3 3c3 1 7 1 11 3 2 1 3 2 3 3v2H3z M3 24h27" {S}/><path d="M24 5l-2 4 M28 8l-3 3 M20 4v4" {S}/></svg>',
    f'<svg viewBox="0 0 32 32"><path d="M16 5c7 0 12 4.5 12 10s-5 10-12 10c-1.6 0-3-.2-4.4-.6L6 27l1.6-5C5.4 20 4 17.6 4 15c0-5.5 5-10 12-10z" {S}/><path d="M17 12a4 4 0 0 1 0 6 M20 10a7 7 0 0 1 0 10" {S}/></svg>',
    f'<svg viewBox="0 0 32 32"><path d="M4 15L16 5l12 10 M7 13v14h18V13" {S}/><path d="M13 27v-8h6v8" {S}/></svg>',
]
LEASH = [('L', 'Lead', 'Водиш', 'ставаш спокойният водач, когото кучето следва с удоволствие.'),
         ('E', 'Engage', 'Ангажираш', 'игри и задачи, които изгарят енергията, преди да стане беля.'),
         ('A', 'Award', 'Награждаваш', 'точната награда в точния момент и доброто поведение остава.'),
         ('S', 'Shape', 'Оформяш', 'стъпка по стъпка от „седни“ до разходка без дърпане.'),
         ('H', 'Habit', 'Навик', 'правиш го навик за 30 дни, за да остане за цял живот.')]
RES = ['Разходка без дърпане', 'Тишина вместо лаене', 'Цели обувки, мебели и кабели', 'Кученце, научено къде да ходи', 'Куче, което идва при първото повикване']
lh = ''.join(f'<div class="lr"><span class="ll">{a}</span><div><b>{b} ({c})</b> - {d}</div></div>' for a, b, c, d in LEASH)
rs = ''.join(f'<div class="ri"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" {SO}/></svg>{x}</div>' for x in RES)
css = f"""{F}@page{{size:315mm 220mm;margin:0}}body{{margin:0;font-family:OSC}} .a{{position:absolute}} .c{{text-align:center}}
/* лице: x 162-310 */
.badge{{left:169mm;top:13mm;width:25mm;height:25mm;border-radius:50%;background:{OR};color:#fff;box-sizing:border-box;padding-top:5.4mm;
  text-align:center;font:800 10.2pt/1.16 OSC;transform:rotate(-12deg)}}
.ft{{left:162mm;width:148mm;top:33mm;font:800 35pt/1.02 OSC;color:{TE};text-transform:uppercase;letter-spacing:-.005em}} .ft .o{{color:{OR}}}
.lea{{left:162mm;width:148mm;top:163mm;font:800 44pt/1 OSC;color:{TE};letter-spacing:.02em}}
.paws{{left:176mm;width:120mm;top:187mm;display:flex;justify-content:space-between}} .paws svg{{width:5.6mm;height:5.6mm}}
.fs{{left:167mm;width:138mm;top:200.5mm;height:14.5mm;display:flex;align-items:center;justify-content:center;font:700 11.5pt/1.18 OSC;color:#fff}}
.spbg{{left:153mm;width:9mm;top:0;height:220mm;background:{TE}}} .band{{left:157mm;width:158mm;top:200.5mm;height:19.5mm;background:{TE}}}
.icons{{left:170mm;width:132mm;top:202.5mm;display:flex;justify-content:space-between}} .icons svg{{width:11mm;height:11mm}}
/* гръб: x 153-162 */
.sp{{left:57.5mm;top:105.5mm;width:200mm;height:9mm;transform:rotate(90deg);display:flex;justify-content:space-between;align-items:center;
  padding:0 14mm;box-sizing:border-box;white-space:nowrap}}
.sp .s2{{font:800 12pt OSC;color:#fff;letter-spacing:.03em;text-transform:uppercase}} .sp .s2 .o{{color:{OR}}} .sp .s3{{font:400 8.5pt OSC;color:#fff;letter-spacing:.06em}}
/* задна: x 5-153 */
.bk{{left:16mm;width:126mm;color:{TE}}}
.bh{{top:14mm;font:800 19pt/1.16 OSC;text-align:center}} .bh .o{{color:{OR}}}
.bi{{top:40mm;font:400 11.6pt/1.36 OSC;text-align:center}}
.lbox{{top:64mm;background:rgba(255,255,255,.82);border-radius:3mm;padding:3.4mm 4.5mm 2.6mm}}
.lbox .lt{{font:800 12.5pt OSC;letter-spacing:.06em;margin-bottom:1.6mm;text-align:center}}
.lr{{display:flex;gap:2.8mm;align-items:center;font:400 10.8pt/1.3 OSC;margin-bottom:2mm}}
.ll{{flex:none;width:7.4mm;height:7.4mm;border-radius:50%;background:{TE};color:#fff;font:800 12pt/7.4mm OSC;text-align:center}}
.rh{{top:139mm;font:800 12.5pt OSC;letter-spacing:.06em;text-align:center}}
.rl{{top:147mm;left:33mm;width:100mm}} .ri{{display:flex;align-items:center;gap:2.2mm;font:700 12pt/1.25 OSC;color:{TE};margin-bottom:1.3mm}} .ri svg{{width:5mm;height:5mm;flex:none}}
.logo{{left:61.5mm;top:186mm;width:35mm;text-align:center;font:700 8.5pt/1.2 OSC;color:{TE};letter-spacing:.08em}} .logo img{{width:11mm;height:13mm;display:block;margin:0 auto 1mm}}
"""
html = f"""<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="a badge">ПРАКТИЧНО<br>ЛЕСНО<br>ПОЛЕЗНО</div>
<div class="a c ft"><span class="o">Щастливо</span> куче,<br><span class="o">щастлив</span> стопанин</div>
<div class="a c lea">L.E.A.S.H.</div><div class="a paws">{PAW * 5}</div>
<div class="a spbg"></div><div class="a band"></div><div class="a c fs"><div>Научи как с лесната система L.E.A.S.H. за кученца и възрастни кучета, да спреш дърпането на каишката, лаенето, изгризаните обувки и „изненадите“ вкъщи.</div></div>

<div class="a sp"><span class="s3">ЗЛАТЕН КЛЮЧ</span><span class="s2"><span class="o">Щастливо</span> куче, <span class="o">щастлив</span> стопанин</span><span class="s3">L.E.A.S.H.</span></div>
<div class="a bk bh">Как да имаш <span class="o">послушно, спокойно и щастливо</span> куче - без викане, без наказания</div>
<div class="a bk bi">Кучето не е „инат“. То просто не знае какво искаш от него. Тази книга ти дава ясна система - пет лесни стъпки, които работят и при малко кученце, и при възрастно куче с лоши навици.</div>
<div class="a bk lbox"><div class="lt">СИСТЕМАТА L.E.A.S.H.</div>{lh}</div>
<div class="a bk rh">КАКВО ЩЕ ПОСТИГНЕШ</div><div class="a rl">{rs}</div>

</body></html>"""
open('out/cover.html', 'w').write(html)
HTML('out/cover.html', base_url='.').write_pdf('out/cover_text.pdf')
d = fitz.open(); MM = 72 / 25.4; p = d.new_page(width=315 * MM, height=220 * MM)
p.insert_image(p.rect, filename='bg_cmyk.jpg')
t = fitz.open('out/cover_text.pdf'); p.show_pdf_page(p.rect, t, 0)
# лого: CMYK (цветът на гърба) + маска, без RGB
import numpy as np
from PIL import Image
from PIL import ImageCms
lim = Image.open('/home/claude/zk-banner-staging/prepress/brand/ZK_logo_vertical_gold_transparent.png'); lim = lim.resize((lim.width * 2, lim.height * 2), Image.LANCZOS)
t_ = ImageCms.buildTransform('/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/sRGB.icc', '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc', 'RGB', 'CMYK', renderingIntent=ImageCms.Intent.PERCEPTUAL)
al = np.array(lim.getchannel('A')); cm = np.asarray(ImageCms.applyTransform(lim.convert('RGB'), t_))
h, w = al.shape; pm = fitz.Pixmap(fitz.csCMYK, w, h, np.dstack([cm, al]).astype('uint8').tobytes(), True)
LW = 35 * MM; LH = LW * h / w; X = 55 * MM - LW / 2; Y = 184 * MM
p.insert_image(fitz.Rect(X, Y, X + LW, Y + LH), pixmap=pm)
bc = fitz.open('bc_DOGS.pdf'); r = bc[0].rect
p.show_pdf_page(fitz.Rect(102 * MM, 180 * MM, 102 * MM + r.width, 180 * MM + r.height), bc, 0)
d.save('out/cover_raw.pdf', deflate=True)
subprocess.run(['python3', '/home/claude/zk-banner-staging/prepress/tools/localize/to_cmyk.py', 'out/cover_raw.pdf', 'out/Cover_DOGS_BG_print_5mm_bleed.pdf'], check=True)
print('ok')
