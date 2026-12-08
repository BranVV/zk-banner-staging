"""Корица RO: BG корицата без векторния текст и баркода (strip.py) + сръбски текст. 315x220 мм, гръб като BG, без баркод (RO ISBN още няма)."""
import fitz
from weasyprint import HTML
P = lambda v: v/72*25.4          # pt -> mm
BL = [('Desenezi de la prima pagină', 'Nicio teorie fără exercițiu - pe fiecare pagină desenezi ceva.'),
      ('Fără talent, doar metodă', 'Sistemul FLOW împarte fiecare desen în pași simpli, pe care oricine îi poate urma. Ai nevoie doar de un creion și de dorință.'),
      ('Toate tipurile de desen, un singur ghid', 'Creion, acuarelă, pasteluri - totul într-o singură carte. Începe cu creionul, înainte să adaugi culoarea. Învață bazele, apoi experimentează cu tehnici diferite.'),
      ('Te vei desprinde de ecrane', '75 de exerciții înseamnă 75 de momente de liniște, concentrare și satisfacție creativă, departe de telefon și calculator. Desenul este o meditație cu creionul în mână.'),
      ('Timp de calitate în familie', 'Cartea este perfectă pentru desenat cu copiii (10+). Desenați împreună, comparați rezultatele, râdeți și inspirați-vă unii pe alții - fără ecrane, fără zgomot.')]
lis = ''.join(f'<p><b>{a}</b> - {b}</p>' for a, b in BL)
css = f"""@page{{size:315mm 220mm;margin:0}}body{{margin:0}}
.a{{position:absolute}} .c{{text-align:center}}
.f1{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(50):.1f}mm;font:700 27pt/1 'Liberation Serif';color:#222}}
.f2{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(78):.1f}mm;font:700 43pt/1 'Liberation Serif';color:#222}}
.fs{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(553):.1f}mm;font:400 17.5pt/1 'Fira Sans';color:#222;letter-spacing:.01em}}
.bh{{left:{P(60):.1f}mm;width:{P(327):.1f}mm;top:{P(128):.1f}mm;font:700 14pt/1.18 'Liberation Serif';color:#222}}
.bh .l1{{font-size:19pt}}
.bt{{left:{P(87):.1f}mm;width:{P(272):.1f}mm;top:{P(204):.1f}mm;font:400 8.9pt/{P(12.4):.2f}mm 'Fira Sans';color:#222;text-align:justify;hyphens:auto;hyphenate-character:'-'}}
.bt p{{margin:0}} .bt b{{font-weight:700}}
.sp{{left:{P(447)-100:.1f}mm;top:{P(397)-5:.1f}mm;width:200mm;height:10mm;transform:rotate(90deg);display:flex;align-items:center;white-space:nowrap}}
.sp .s1{{position:absolute;left:{P(223)-P(397)+100:.1f}mm;font:700 13pt 'Liberation Serif';color:#222}}
.sp .s2{{position:absolute;right:{200-(P(568)-P(397)+100):.1f}mm;font:400 9pt 'Fira Sans';color:#222;letter-spacing:.03em}}"""
h = f"""<!doctype html><html lang="ro"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="a c f1">DESENEAZĂ</div><div class="a c f2">CU UȘURINȚĂ!</div>
<div class="a c fs">GHID PRACTIC DE DESEN</div>
<div class="a c bh"><div class="l1">5 MOTIVE</div>PENTRU CARE ACEASTĂ<br>CARTE ÎȚI VA SCHIMBA<br>PRIVIREA ASUPRA DESENULUI:</div>
<div class="a bt">{lis}</div>
<div class="a sp"><span class="s1">DESENEAZĂ CU UȘURINȚĂ!</span><span class="s2">GOLDEN KEY PUBLISHING LTD</span></div>
</body></html>"""
open('out/cover_ro.html', 'w').write(h); HTML('out/cover_ro.html', base_url='.').write_pdf('out/cover_text_ro.pdf')
d = fitz.open('cov/cover_clean.pdf'); t = fitz.open('out/cover_text_ro.pdf')
d[0].show_pdf_page(d[0].rect, t, 0); d.save('out/cover_raw_ro.pdf', deflate=True); print('ok')
