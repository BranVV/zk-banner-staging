"""Корица RS/RO: оригиналният фон (CMYK картина + полумесецът) + нов векторен текст.
python3 cover.py LANG  ->  cover_<LANG>.pdf (315x220 мм = 2x(148+5) + гръб 9 мм)"""
import sys, io
from weasyprint import HTML
from pypdf import PdfReader, PdfWriter
L = sys.argv[1]
NAVY = 'rgb(0% 10.79% 37.14%)'   # = CMYK 100/74.5/12.2/57.7 след to_cmyk (цветът на BG корицата)
RED = 'rgb(85.1% 0% 0%)'          # = CMYK 0/100/100/14.9
T = {
 'rs': dict(t1='TURSKI JEZIK', t2='ZA POČETNIKE', sub='LAK TURSKI ZA PUTOVANJA I SVAKODNEVNE<br>RAZGOVORE - BEZ KOMPLIKOVANE GRAMATIKE',
            badge=('PRAKTIČNO', 'LAKO', 'KORISNO'), band='GOVORI TURSKI SAMOUVERENO U STVARNIM SITUACIJAMA', pub='IZDAVAČKA KUĆA ZLATNI KLJUČ',
            spine='TURSKI JEZIK ZA POČETNIKE',
            back=[('Govori u stvarnim situacijama', 'Naučićeš reči i izraze koje možeš odmah da koristiš. U hotelu. U restoranu. U prodavnici. U taksiju. Na ulici.'),
                  ('Razumi šta ti govore', 'Nećeš samo da bubaš pojedinačne reči. Počećeš da prepoznaješ cele izraze i česta pitanja.'),
                  ('Bez teške gramatike', 'Nećeš početi od pravila, vremena i stranica teorije. Prvo ćeš naučiti ono što ti treba da se snađeš.'),
                  ('Putuj opuštenije po Turskoj', 'Zamisli da sedneš u restoran i sam naručiš. Malo turskog može celo tvoje putovanje da učini lakšim.'),
                  ('Počni od apsolutne nule', 'Ne moraš već da znaš turski. Knjiga počinje od osnova i vodi te napred kroz lake primere. Od prvih reči do kratkih razgovora koje možeš da koristiš svaki dan.')]),
 'ro': dict(t1='LIMBA TURCĂ', t2='PENTRU ÎNCEPĂTORI', sub='TURCĂ UȘOARĂ PENTRU CĂLĂTORII ȘI CONVERSAȚII<br>DE ZI CU ZI - FĂRĂ GRAMATICĂ COMPLICATĂ',
            badge=('PRACTIC', 'UȘOR', 'UTIL'), band='VORBEȘTE TURCA CU ÎNCREDERE ÎN SITUAȚII REALE', pub='GOLDEN KEY PUBLISHING LTD.',
            spine='LIMBA TURCĂ PENTRU ÎNCEPĂTORI',
            back=[('Vorbește în situații reale', 'Vei învăța cuvinte și expresii pe care le poți folosi imediat. La hotel. La restaurant. În magazin. În taxi. Pe stradă.'),
                  ('Înțelege ce ți se spune', 'Nu vei învăța doar cuvinte separate. Vei începe să recunoști expresii întregi și întrebări frecvente.'),
                  ('Fără gramatică grea', 'Nu vei începe cu reguli, timpuri și pagini de teorie. Mai întâi vei învăța ce îți trebuie ca să te descurci.'),
                  ('Călătorește mai liniștit în Turcia', 'Imaginează-ți că te așezi la restaurant și comanzi singur. Puțină turcă îți poate face toată călătoria mai ușoară.'),
                  ('Începe de la zero absolut', 'Nu trebuie să știi deja turcă. Cartea pornește de la bază și te duce mai departe cu exemple simple. De la primele cuvinte la conversații scurte pe care le poți folosi în fiecare zi.')]),
}[L]
back = ''.join(f'<p><b>{a}</b> - {b}</p>' for a, b in T['back'])
orn = (f'<svg viewBox="0 0 780 16" style="width:78mm;height:1.6mm;display:block;margin:0 auto"><path d="M0 8H360M420 8H780" stroke="{NAVY}" stroke-width="2"/>'
       f'<path d="M390 0L398 8L390 16L382 8Z M372 4.5L375.5 8L372 11.5L368.5 8Z M408 4.5L411.5 8L408 11.5L404.5 8Z" fill="{NAVY}"/></svg>')
html = f"""<html><head><meta charset="utf-8"><style>
@page {{ size: 315mm 220mm; margin: 0; }} body {{ margin: 0; font-family: 'Fira Sans'; }}
.a {{ position: absolute; }}
.ft {{ left: 182mm; width: 132mm; top: 40mm; text-align: center; }}
.t1 {{ font: 800 33pt/1 'Fira Sans'; color: {NAVY}; letter-spacing: .01em; }}
.t2 {{ font: 800 31pt/1 'Fira Sans'; color: {RED}; margin-top: 2.2mm; }}
.sub {{ font: 400 13.2pt/1.3 'Fira Sans'; color: {NAVY}; margin-top: 3mm; }}
.badge {{ left: {283.1 - 17.8}mm; top: {132.9 - 17.8}mm; width: 35.6mm; height: 35.6mm; border-radius: 50%; background: {RED};
          display: flex; flex-direction: column; justify-content: center; align-items: center; }}
.badge .r {{ position: absolute; left: 1.4mm; top: 1.4mm; right: 1.4mm; bottom: 1.4mm; border: .55mm solid #fff; border-radius: 50%; }}
.badge span {{ font: 800 10pt/1.3 'Fira Sans'; color: #fff; letter-spacing: .03em; }}
.band1 {{ left: 162mm; width: 153mm; top: 196.3mm; text-align: center; font: 300 14pt 'Fira Sans'; color: #fff; }}
.band2 {{ left: 162mm; width: 153mm; top: 205.2mm; text-align: center; font: 400 10.5pt 'Fira Sans'; color: #fff; letter-spacing: .02em; }}
.spine {{ left: 157.5mm; top: 110mm; width: 0; height: 0; }}
.spine div {{ position: absolute; left: 0; top: 0; transform: translate(-50%, -50%) rotate(90deg); white-space: nowrap; font: 800 13pt/1 'Fira Sans'; color: #fff; letter-spacing: .03em; }}
.bt {{ left: 12mm; width: 138mm; top: 12mm; text-align: center; }}
.bt .t1 {{ font-size: 30pt; }} .bt .t2 {{ font-size: 28pt; margin-top: 1.6mm; }}
.bb {{ left: 19mm; width: 121mm; top: 40mm; font: 400 10.2pt/1.34 'Fira Sans'; color: {NAVY}; text-align: justify; hyphens: manual; }}
.bb p {{ margin: 0 0 1.8mm; }} .bb b {{ font-weight: 700; }}
</style></head><body>
<div class="a ft"><div class="t1">{T['t1']}</div><div class="t2">{T['t2']}</div><div style="margin-top:3.4mm">{orn}</div><div class="sub">{T['sub']}</div></div>
<div class="a badge"><div class="r"></div>{''.join(f'<span>{b}</span>' for b in T['badge'])}</div>
<div class="a band1">{T['band']}</div><div class="a band2">{T['pub']}</div>
<div class="a spine"><div>{T['spine']}</div></div>
<div class="a bt"><div class="t1">{T['t1']}</div><div class="t2">{T['t2']}</div></div>
<div class="a bb">{back}</div>
</body></html>"""
open(f'cover_{L}.html', 'w').write(html)
ov = PdfReader(io.BytesIO(HTML(string=html).write_pdf())).pages[0]
bg = PdfReader('bgonly.pdf').pages[0]
bg.merge_page(ov)
w = PdfWriter(); w.add_page(bg); w.write(f'cover_{L}_rgbtext.pdf')
print('ok', L)
