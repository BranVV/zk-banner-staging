"""Корици BG за Компютърът без страх (pc) и Тай чи на стол (tc): 315x220 мм = 5 + 148 задна + 9 гръб + 148 лице + 5, CMYK.
Фон: артът без текст (OpenAI, zk-banner-staging BG/<BOOK>/2026-12-15-coverart, 2x Lanczos) на лицето, плътен цвят отзад и на гърба.
Текстът е вектор (WeasyPrint), логото CMYK с маска, баркод ISBN (вектор, само K), после to_cmyk.py.
python3 cover.py pc|tc -> out/Cover_<BOOK>_BG_print_5mm_bleed.pdf"""
import sys, subprocess, os
import fitz, numpy as np
from PIL import Image
from weasyprint import HTML

def cmyk_gcr(rgb):
    """RGB -> CMYK през ICC профил FOGRA39 (ISO Coated v2, офсет на гланц), перцептивно."""
    from PIL import ImageCms
    im = rgb if isinstance(rgb, Image.Image) else Image.fromarray(np.asarray(rgb, 'uint8'))
    t = ImageCms.buildTransform('/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/sRGB.icc',
                                '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc',
                                'RGB', 'CMYK', renderingIntent=ImageCms.Intent.PERCEPTUAL)
    return np.asarray(ImageCms.applyTransform(im.convert('RGB'), t))
B = sys.argv[1]
os.makedirs('out', exist_ok=True)
MM = 72 / 25.4; DPI = 300; PX = lambda mm: round(mm / 25.4 * DPI)
OR = 'rgb(242,140,40)'
F = ''.join(f'@font-face{{font-family:OSC;font-weight:{w};src:url(fonts/OSC-{n}.ttf)}}' for n, w in [('Light', 300), ('Regular', 400), ('Bold', 700), ('ExtraBold', 800)])

if B == 'pc':
    ART, BACK, SPINE, TX, ACC = 'pc_art.png', (14, 84, 57), (8, 58, 40), '#fff', OR
    LOGO = (0, 0, 0, 0)  # бяло лого върху зелено
    CROP = 'top'
    ISBN, BC, NAME, TITLE = '978-619-7808-49-0', 'bc_PC.pdf', 'Cover_PC_BG_print_5mm_bleed.pdf', 'Компютърът без страх'
    S = f'fill="none" stroke="{OR}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    EASY = [('E', 'Explore', 'Опознаваш', 'екранът, мишката и клавиатурата спират да те плашат.'),
            ('A', 'Act', 'Действаш', 'пращаш имейл, отваряш снимка, пишеш писмо, стъпка по стъпка.'),
            ('S', 'Safe', 'Пазиш се', 'разпознаваш измамите и плащаш сметките без страх.'),
            ('Y', 'Yourself', 'Сам', 'правиш всичко сам, без да чакаш някой да има време за теб.')]
    RES = ['Видео разговор с децата и внуците', 'Снимките от телефона, подредени на компютъра', 'Имейл, Google и YouTube без объркване',
           'Сметки и банка от вкъщи, без опашки', 'Без страх, че ще счупиш нещо с грешен клик']
    sys_rows = ''.join(f'<div class="lr"><span class="ll">{a}</span><div><b>{b} ({c})</b> - {d}</div></div>' for a, b, c, d in EASY)
    res = ''.join(f'<div class="ri"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" {S}/></svg>{x}</div>' for x in RES)
    css = f"""
.pill{{left:196mm;width:80mm;top:15mm;height:9.5mm;border-radius:5mm;background:{OR};color:#fff;font:800 12.5pt/9.5mm OSC;text-align:center;letter-spacing:.03em}}
.ft{{left:162mm;width:148mm;top:27mm;text-align:center;font:800 43pt/1.0 OSC;color:#fff;text-transform:uppercase}} .ft .o{{color:{OR};font-size:52pt}}
.fs{{left:172mm;width:128mm;top:69mm;text-align:center;font:400 13pt/1.3 OSC;color:#fff}}
.fs2{{left:172mm;width:128mm;top:83mm;text-align:center;font:700 10.2pt/1.25 OSC;color:{OR};letter-spacing:.02em}}
.sp{{left:57.5mm;top:105.5mm;width:200mm;height:9mm;transform:rotate(90deg);display:flex;justify-content:space-between;align-items:center;padding:0 14mm;box-sizing:border-box;white-space:nowrap}}
.sp .s2{{font:800 12pt OSC;color:#fff;letter-spacing:.03em;text-transform:uppercase}} .sp .s2 .o{{color:{OR}}} .sp .s3{{font:400 8.5pt OSC;color:#fff;letter-spacing:.06em}}
.bk{{left:16mm;width:126mm;color:#fff}}
.bh{{top:13mm;font:800 18.5pt/1.18 OSC;text-align:center}} .bh .o{{color:{OR}}}
.bi{{top:37mm;font:400 11.2pt/1.36 OSC;text-align:center}}
.lbox{{top:58mm;background:rgba(255,255,255,.95);border-radius:3mm;padding:3.4mm 4.5mm 2.4mm;color:rgb(8,58,40)}}
.lbox .lt{{font:800 12.5pt OSC;letter-spacing:.06em;margin-bottom:1.8mm;text-align:center}}
.lr{{display:flex;gap:2.8mm;align-items:center;font:400 10.6pt/1.3 OSC;margin-bottom:2mm}}
.ll{{flex:none;width:7.4mm;height:7.4mm;border-radius:50%;background:rgb(14,84,57);color:#fff;font:800 12pt/7.4mm OSC;text-align:center}}
.rh{{top:117mm;font:800 12.5pt OSC;letter-spacing:.06em;text-align:center}}
.rl{{top:125mm;left:24mm;width:118mm}} .ri{{display:flex;align-items:center;gap:2.2mm;font:700 11.6pt/1.25 OSC;color:#fff;margin-bottom:1.4mm}} .ri svg{{width:5mm;height:5mm;flex:none}}
.logo{{left:44mm;top:186mm;width:35mm;text-align:center;font:700 8.5pt/1.2 OSC;color:#fff;letter-spacing:.08em}}
"""
    body = f"""<div class="a pill">СИСТЕМАТА E.A.S.Y.</div>
<div class="a ft">Компютърът<br><span class="o">без страх</span></div>
<div class="a fs">Научи се да работиш самостоятелно с компютъра -<br>стъпка по стъпка, с ясни картинки</div>
<div class="a fs2">СПЕЦИАЛНО ЗА ХОРА, КОИТО НЕ СА ИЗРАСНАЛИ С КОМПЮТРИТЕ</div>
<div class="a sp"><span class="s3">ЗЛАТЕН КЛЮЧ</span><span class="s2">Компютърът <span class="o">без страх</span></span><span class="s3">E.A.S.Y.</span></div>
<div class="a bk bh">Без сложни думи. Без бързане.<br><span class="o">Без „дай аз“.</span></div>
<div class="a bk bi">Тази книга е за всеки, който сяда пред компютъра с притеснение. Обяснява всичко с прости думи и ясни картинки, урок по урок, така че да се справяш сам.</div>
<div class="a bk lbox"><div class="lt">СИСТЕМАТА E.A.S.Y.</div>{sys_rows}</div>
<div class="a bk rh">КАКВО ЩЕ НАУЧИШ</div><div class="a rl">{res}</div>
"""
else:
    ART, BACK, SPINE, TX, ACC = 'tc_art.png', (249, 240, 226), (15, 94, 90), 'rgb(15,94,90)', OR
    LOGO = (205, 64, 89, 140)
    CROP = 'center'
    ISBN, BC, NAME, TITLE = '978-619-7808-52-0', 'bc_TAICHI.pdf', 'Cover_TAICHI_BG_print_5mm_bleed.pdf', 'Тай чи на стол'
    TE = 'rgb(15,94,90)'
    S = f'fill="none" stroke="{OR}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    SEAT = [('S', 'Soft', 'Меко', 'бавни, плавни движения в собствено темпо.'),
            ('E', 'Easy', 'Лесно дишане', 'спокоен ритъм на дишане.'),
            ('A', 'Aligned', 'Изправено', 'изправена стойка с движение на раменете, гърба и кръста.'),
            ('T', 'Tai chi', 'Тай чи', 'движенията се свързват в кратък бавен поток от 10 минути.')]
    RES = ['Сутрешна рутина на стола до масата', 'Без лягане на пода и без уреди', 'Само 10 минути на ден',
           '28-дневна програма с картинка за всяко движение', 'И за хора, които не са спортували от години']
    sys_rows = ''.join(f'<div class="lr"><span class="ll">{a}</span><div><b>{b} ({c})</b> - {d}</div></div>' for a, b, c, d in SEAT)
    res = ''.join(f'<div class="ri"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" {S}/></svg>{x}</div>' for x in RES)
    css = f"""
.badge{{left:167mm;top:11mm;width:26mm;height:26mm;border-radius:50%;background:{OR};color:#fff;box-sizing:border-box;padding-top:6.2mm;text-align:center;font:800 9.6pt/1.18 OSC;transform:rotate(-10deg)}}
.ft{{left:186mm;width:124mm;top:12mm;text-align:center;font:800 44pt/1.0 OSC;color:{TE};text-transform:uppercase}} .ft .o{{color:{OR}}}
.seat{{left:162mm;width:148mm;top:158mm;text-align:center;font:800 42pt/1 OSC;color:{TE};letter-spacing:.02em}}
.fs{{left:172mm;width:128mm;top:176mm;text-align:center;font:700 11.6pt/1.3 OSC;color:{TE}}}
.band{{left:162mm;width:153mm;top:199mm;height:23mm;background:{TE}}}
.bt{{left:170mm;width:132mm;top:202mm;text-align:center;font:700 10.6pt/1.3 OSC;color:#fff}}
.sp{{left:57.5mm;top:105.5mm;width:200mm;height:9mm;transform:rotate(90deg);display:flex;justify-content:space-between;align-items:center;padding:0 14mm;box-sizing:border-box;white-space:nowrap}}
.sp .s2{{font:800 12pt OSC;color:#fff;letter-spacing:.03em;text-transform:uppercase}} .sp .s2 .o{{color:{OR}}} .sp .s3{{font:400 8.5pt OSC;color:#fff;letter-spacing:.06em}}
.bk{{left:16mm;width:126mm;color:{TE}}}
.bh{{top:13mm;font:800 18.5pt/1.18 OSC;text-align:center}} .bh .o{{color:{OR}}}
.bi{{top:37mm;font:400 11.2pt/1.36 OSC;text-align:center}}
.lbox{{top:58mm;background:rgba(255,255,255,.85);border-radius:3mm;padding:3.4mm 4.5mm 2.4mm}}
.lbox .lt{{font:800 12.5pt OSC;letter-spacing:.06em;margin-bottom:1.8mm;text-align:center}}
.lr{{display:flex;gap:2.8mm;align-items:center;font:400 10.6pt/1.3 OSC;margin-bottom:2mm}}
.ll{{flex:none;width:7.4mm;height:7.4mm;border-radius:50%;background:{TE};color:#fff;font:800 12pt/7.4mm OSC;text-align:center}}
.rh{{top:117mm;font:800 12.5pt OSC;letter-spacing:.06em;text-align:center}}
.rl{{top:125mm;left:24mm;width:118mm}} .ri{{display:flex;align-items:center;gap:2.2mm;font:700 11.6pt/1.25 OSC;color:{TE};margin-bottom:1.4mm}} .ri svg{{width:5mm;height:5mm;flex:none}}
.logo{{left:44mm;top:186mm;width:35mm;text-align:center;font:700 8.5pt/1.2 OSC;color:{TE};letter-spacing:.08em}}
"""
    body = f"""<div class="a badge">ЛЕСНО<br>И СПОКОЙНО<br>У ДОМА</div>
<div class="a ft">Тай чи<br><span class="o">на стол</span></div>
<div class="a seat">S.E.A.T.</div>
<div class="a fs">28 дни по 10 минути - за повече движение,<br>гъвкавост и спокойствие у дома</div>
<div class="a band"></div><div class="a bt">Специално за хора над 55, които искат<br>да се движат повече у дома</div>
<div class="a sp"><span class="s3">ЗЛАТЕН КЛЮЧ</span><span class="s2">Тай чи <span class="o">на стол</span></span><span class="s3">S.E.A.T.</span></div>
<div class="a bk bh">10 минути на ден. На стола до масата.<br><span class="o">Без лягане на пода.</span></div>
<div class="a bk bi">Не е нужно да си спортувал, за да започнеш. Тази книга ти дава кратка рутина и ясен план ден по ден - седнал на стол, в твоето темпо.</div>
<div class="a bk lbox"><div class="lt">СИСТЕМАТА S.E.A.T.</div>{sys_rows}</div>
<div class="a bk rh">КАКВО ПОЛУЧАВАШ</div><div class="a rl">{res}</div>
"""

# ---------- фон: задна + гръб плътен цвят, лице = артът (2x Lanczos, cover) ----------
W, H = PX(315), PX(220)
bg = Image.new('RGB', (W, H), BACK)
bg.paste(Image.new('RGB', (PX(9), H), SPINE), (PX(153), 0))
art = Image.open(ART).convert('RGB'); art = art.resize((art.width * 2, art.height * 2), Image.LANCZOS)
fw, fh = W - PX(162), H
s = fw / art.width; art = art.resize((fw, round(art.height * s)), Image.LANCZOS)
dy = art.height - fh
top = dy if CROP == 'top' else dy // 2
bg.paste(art.crop((0, top, fw, top + fh)), (PX(162), 0))
Image.fromarray(cmyk_gcr(bg), 'CMYK').save('out/bg_cmyk.jpg', quality=95, dpi=(DPI, DPI))

css0 = f"{F}@page{{size:315mm 220mm;margin:0}}body{{margin:0;font-family:OSC}} .a{{position:absolute}}"
html = f'<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css0}{css}</style></head><body>{body}</body></html>'
open(f'out/cover_{B}.html', 'w').write(html)
HTML(f'out/cover_{B}.html', base_url='.').write_pdf(f'out/cover_{B}_text.pdf')
d = fitz.open(); p = d.new_page(width=315 * MM, height=220 * MM)
p.insert_image(p.rect, filename='out/bg_cmyk.jpg')
p.show_pdf_page(p.rect, fitz.open(f'out/cover_{B}_text.pdf'), 0)
# лого: истинското лого (злато, от Bran 15.12.2026), RGBA -> CMYK + алфа
lim = Image.open('/home/claude/covers/zk_logo_v2.png'); lim = lim.resize((lim.width * 2, lim.height * 2), Image.LANCZOS)
al = np.array(lim.getchannel('A')); cm = cmyk_gcr(lim.convert('RGB'))
h, w = al.shape; buf = np.dstack([cm, al]).astype('uint8')
pm = fitz.Pixmap(fitz.csCMYK, w, h, buf.tobytes(), True)
LW = 38 * MM; LH = LW * h / w; X = 55 * MM - LW / 2; Y = 179 * MM
p.insert_image(fitz.Rect(X, Y, X + LW, Y + LH), pixmap=pm)
# баркод (вектор, само K) на задната корица
bc = fitz.open(f'/home/claude/isbn/{BC}'); r = bc[0].rect
p.show_pdf_page(fitz.Rect(102 * MM, 180 * MM, 102 * MM + r.width, 180 * MM + r.height), bc, 0)
p.set_trimbox(fitz.Rect(5 * MM, 5 * MM, 310 * MM, 215 * MM)); p.set_bleedbox(p.rect)
d.save(f'out/cover_{B}_raw.pdf', deflate=True)
subprocess.run(['python3', '/home/claude/zk-banner-staging/prepress/tools/localize/to_cmyk.py', f'out/cover_{B}_raw.pdf', f'out/{NAME}', '--icc'], check=True)
print('ok', NAME)
