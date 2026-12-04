"""Корица RS: BG фон (с преведени надписи в макета) + сръбски текст. 315x220 мм, гръб 9 мм (153-162)."""
import fitz
from weasyprint import HTML
LB='rgb(138,186,213)'
F=''.join(f'@font-face{{font-family:OSC;font-weight:{w};src:url(fonts/OSC-{n}.ttf)}}' for n,w in [('Light',300),('Regular',400),('Bold',700),('ExtraBold',800)])
BL=[('Mir pred računarom:','Prestaćeš da buljiš u kursor koji trepće i da se pitaš odakle da počneš. Imaćeš uređen postupak za pravljenje dokumenta ili prezentacije - korak po korak.'),
('Uredni Word dokumenti:','Sistem C.L.E.A.R. svaki zadatak deli na pet jasnih koraka - od cilja do završne provere. Bez nasumičnog kliktanja i bez haosa u formatiranju.'),
('Prezentacije koje se razumeju:','Znaćeš kako da rasporediš informacije po slajdovima, koliko teksta da koristiš i kako da dodaješ slike, a da ne pretrpaš prezentaciju.'),
('Manje izgubljenog vremena:','Zadatke zbog kojih si do sada gledao nekoliko YouTube videa i probao razna dugmad radićeš na jasan način koji možeš da ponoviš. Nećeš morati svaki put ispočetka da tražiš kako se radi jedna te ista stvar.'),
('Nezavisnost od tuđe pomoći:','Kada treba da središ dokument, dodaš tabelu ili pripremiš prezentaciju, nećeš morati da čekaš da se iskusniji kolega oslobodi.')]
lis=''.join(f'<li><b>{a}</b> {b}</li>' for a,b in BL)
css=f"""{F}@page{{size:315mm 220mm;margin:0}}body{{margin:0;font-family:OSC}}
.a{{position:absolute}} .c{{text-align:center}}
.bt{{left:5mm;width:148mm;top:10.2mm;font:800 37pt/1.08 OSC;color:#fff}}
.blurb{{left:26.9mm;width:104.2mm;top:41.3mm;font:300 12.1pt/5.95mm OSC;color:{LB};text-align:justify;hyphens:auto}}
.blurb b{{font-weight:700}} .blurb ul{{margin:0;padding:0;list-style:none}}
.blurb li{{position:relative;padding-left:6.3mm}} .blurb li::before{{content:'•';position:absolute;left:1.2mm}}
.au{{left:162mm;width:148mm;top:14.6mm;font:400 19pt OSC;color:{LB}}}
.ft{{left:162mm;width:148mm;top:26.4mm;font:800 51pt/1.1 OSC;color:#fff}}
.fs{{left:166mm;width:140mm;top:68.6mm;font:400 14.2pt/1.3 OSC;color:{LB};text-transform:uppercase}}
.pub{{left:162mm;width:148mm;top:205.6mm;font:400 12.5pt OSC;color:{LB};letter-spacing:.02em}}
.sp{{left:57.5mm;top:105.5mm;width:200mm;height:9mm;transform:rotate(90deg);display:flex;justify-content:space-between;align-items:center;
 padding:0 12mm;box-sizing:border-box;white-space:nowrap}}
.sp .s1,.sp .s3{{font:400 9pt OSC;color:{LB};letter-spacing:.03em}} .sp .s2{{font:800 11.5pt OSC;color:#fff;letter-spacing:.02em}}"""
h=f"""<!doctype html><html lang="sr"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="a c bt">Word i PowerPoint<br>za početnike</div>
<div class="a blurb">Kako da sam praviš uredne Word dokumente i jasne PowerPoint prezentacije, bez sati lutanja, YouTube videa i kliktanja nasumice. Evo kako će ti pomoći naša knjiga:<ul>{lis}</ul></div>
<div class="a c au">Nikola Todorović</div>
<div class="a c ft">Word i PowerPoint<br>za početnike</div>
<div class="a c fs">Praktični vodič za rad sa najčešće korišćenim<br>kancelarijskim programima po sistemu C.L.E.A.R.</div>
<div class="a c pub">IZDAVAČKA KUĆA ZLATNI KLJUČ</div>
<div class="a sp"><span class="s1">PRAKTIČNI VODIČ</span><span class="s2">WORD I POWERPOINT ZA POČETNIKE</span><span class="s3">Nikola Todorović</span></div>
</body></html>"""
open('out/cover.html','w').write(h); HTML('out/cover.html',base_url='.').write_pdf('out/cover_text.pdf')
d=fitz.open(); MM=72/25.4; p=d.new_page(width=315*MM,height=220*MM)
p.insert_image(p.rect,filename='cover_bg_rs.jpg')
t=fitz.open('out/cover_text.pdf'); p.show_pdf_page(p.rect,t,0)
d.save('out/cover_raw.pdf',deflate=True); print('ok')
