"""Корица RS: BG корицата без векторния текст и баркода (strip.py) + сръбски текст. 315x220 мм, гръб като BG, без баркод (RS без ISBN)."""
import fitz
from weasyprint import HTML
P = lambda v: v/72*25.4          # pt -> mm
BL = [('Crtaš od prve stranice', 'Nema teorije bez vežbe - na svakoj stranici nešto crtaš.'),
      ('Bez talenta, samo metod', 'Sistem FLOW razlaže svaki crtež na jednostavne korake koje svako može da prati. Potrebni su ti samo olovka i želja.'),
      ('Sve vrste crtanja, jedan priručnik', 'Olovka, akvarel, pasteli - sve je u jednoj knjizi. Počni olovkom, pre nego što dodaš boju. Nauči osnove, a zatim eksperimentiši sa različitim tehnikama.'),
      ('Odvojićeš se od ekrana', '75 vežbi znači 75 trenutaka mira, koncentracije i kreativnog zadovoljstva, daleko od telefona i računara. Crtanje je meditacija sa olovkom.'),
      ('Kvalitetno porodično vreme', 'Knjiga je savršena za crtanje sa decom (10+). Crtajte zajedno, upoređujte rezultate, smejte se i inspirišite jedni druge - bez ekrana, bez buke.')]
lis = ''.join(f'<p><b>{a}</b> - {b}</p>' for a, b in BL)
css = f"""@page{{size:315mm 220mm;margin:0}}body{{margin:0}}
.a{{position:absolute}} .c{{text-align:center}}
.f1{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(50):.1f}mm;font:700 27pt/1 'Liberation Serif';color:#222}}
.f2{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(78):.1f}mm;font:700 48pt/1 'Liberation Serif';color:#222}}
.fs{{left:{P(487):.1f}mm;width:{P(363):.1f}mm;top:{P(553):.1f}mm;font:400 17.5pt/1 'Fira Sans';color:#222;letter-spacing:.01em}}
.bh{{left:{P(60):.1f}mm;width:{P(327):.1f}mm;top:{P(128):.1f}mm;font:700 14pt/1.18 'Liberation Serif';color:#222}}
.bh .l1{{font-size:19pt}}
.bt{{left:{P(87):.1f}mm;width:{P(272):.1f}mm;top:{P(204):.1f}mm;font:400 9.4pt/{P(13.4):.2f}mm 'Fira Sans';color:#222;text-align:justify;hyphens:auto;hyphenate-character:'-'}}
.bt p{{margin:0}} .bt b{{font-weight:700}}
.sp{{left:{P(447)-100:.1f}mm;top:{P(397)-5:.1f}mm;width:200mm;height:10mm;transform:rotate(90deg);display:flex;align-items:center;white-space:nowrap}}
.sp .s1{{position:absolute;left:{P(223)-P(397)+100:.1f}mm;font:700 15.5pt 'Liberation Serif';color:#222}}
.sp .s2{{position:absolute;right:{200-(P(568)-P(397)+100):.1f}mm;font:400 9pt 'Fira Sans';color:#222;letter-spacing:.03em}}"""
h = f"""<!doctype html><html lang="sr-Latn"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="a c f1">CRTAJ</div><div class="a c f2">SA LAKOĆOM!</div>
<div class="a c fs">PRAKTIČNI PRIRUČNIK ZA CRTANJE</div>
<div class="a c bh"><div class="l1">5 RAZLOGA</div>ZBOG KOJIH ĆE TI OVA<br>KNJIGA PROMENITI<br>POGLED NA CRTANJE:</div>
<div class="a bt">{lis}</div>
<div class="a sp"><span class="s1">CRTAJ SA LAKOĆOM!</span><span class="s2">GOLDEN KEY PUBLISHING LTD</span></div>
</body></html>"""
open('out/cover.html', 'w').write(h); HTML('out/cover.html', base_url='.').write_pdf('out/cover_text.pdf')
d = fitz.open('cov/cover_clean.pdf'); t = fitz.open('out/cover_text.pdf')
d[0].show_pdf_page(d[0].rect, t, 0); d.save('out/cover_raw.pdf', deflate=True); print('ok')
