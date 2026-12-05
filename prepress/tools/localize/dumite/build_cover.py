"""Корица RS: BG корицата без векторния текст (остават растерът и орнаментите) + нов текст на сръбски.
-> out/cover_rs_raw.pdf (после to_cmyk)"""
import pikepdf, io
from weasyprint import HTML
from pypdf import PdfReader, PdfWriter
D = '/home/claude/dumite'
src = pikepdf.open(f'{D}/src/cover_bg.pdf'); pg = src.pages[0]
_im = pg.Resources.XObject['/Im9']
_im.write(open(f'{D}/cover/cv-rs.jpg', 'rb').read(), filter=pikepdf.Name('/DCTDecode'))
H = float(pg.mediabox[3]); W = float(pg.mediabox[2])
ops = pikepdf.parse_content_stream(pg)
WIDE = [(580, 62, 696, 79), (580, 219, 696, 236), (156, 141, 245, 155)]
ORN = [(560, 56, 780, 84), (560, 213, 780, 241), (140, 136, 310, 160)]
def keep(b):
    x0, y0, x1, y1 = b
    for o in ORN:
        if x0 >= o[0] and y0 >= o[1] and x1 <= o[2] and y1 <= o[3]: return True
    for w in WIDE:
        if abs(x0 - w[0]) < 3 and abs(y0 - w[1]) < 3 and abs(x1 - w[2]) < 3 and abs(y1 - w[3]) < 3: return True
    if 435 <= x0 and x1 <= 458 and (y1 < 51 or y0 > 573): return True
    return False
out = []; buf = []; pts = []; kept = dropped = 0; started = False
for i, (a, op) in enumerate(ops):
    o = str(op)
    if i <= 12: out.append((a, op)); continue
    buf.append((a, op))
    if o in ('m', 'l'): pts.append((float(a[0]), float(a[1])))
    elif o == 'c': pts += [(float(a[k]), float(a[k + 1])) for k in (0, 2, 4)]
    elif o == 're': x, y, w, h = map(float, a); pts += [(x, y), (x + w, y + h)]
    if o in ('f', 'f*', 'B', 'b', 'S', 's', 'n'):
        if pts:
            xs = [p[0] for p in pts]; ys = [H - p[1] for p in pts]
            b = (min(xs), min(ys), max(xs), max(ys))
            if keep(b): out += buf; kept += 1
            else:
                dropped += 1
                out += [(aa, oo) for aa, oo in buf if str(oo) in ('q', 'Q', 'BDC', 'EMC')]
        else: out += buf
        buf = []; pts = []
out += buf
pg.Contents = src.make_stream(pikepdf.unparse_content_stream(out))
bio = io.BytesIO(); src.save(bio)
print('kept', kept, 'dropped', dropped)

GOLD = 'rgb(255,188,81)'   # -> CMYK 0/26/68/0 (както в BG корицата)
GOLD2 = 'rgb(255,194,104)'
html = f"""<html><head><style>
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Regular.ttf'); font-weight: 400; }}
@font-face {{ font-family: CG; src: url('{D}/fonts/CormorantGaramond-Bold.ttf'); font-weight: 700; }}
@font-face {{ font-family: N; src: url('/usr/share/fonts/truetype/liberation/LiberationSansNarrow-Regular.ttf'); }}
@page {{ size: {W}pt {H}pt; margin: 0 }} body {{ margin: 0; }}
div {{ position: absolute; }}
.f {{ left: 459.2pt; width: 419.5pt; text-align: center; }}
.author {{ top: 30pt; font: 17pt N; color: #fff; letter-spacing: .3pt; }}
.t {{ font-family: CG; font-weight: 700; color: {GOLD}; line-height: 1; letter-spacing: .5pt; }}
.t1 {{ top: 84pt; font-size: 60pt; }}
.t2 {{ top: 136pt; font-size: 30pt; }}
.t3 {{ top: 161pt; font-size: 60pt; }}
.sub {{ top: 246pt; font: 14.6pt N; color: #fff; line-height: 1.32; }}
.pub {{ top: 580pt; font: 14pt N; color: {GOLD}; letter-spacing: .2pt; }}
.b {{ left: 14.17pt; width: 419.5pt; text-align: center; }}
.bt {{ top: 57pt; font: 700 38.5pt/1.0 CG; color: {GOLD}; }}
.body {{ left: 76pt; width: 294pt; top: 170pt; font: 400 13.2pt/1.3 CG; color: #fff; text-align: justify; hyphens: auto; }}
.body p {{ margin: 0 0 6pt; }}
.body ul {{ margin: 0; padding-left: 0; list-style: none; }}
.body li {{ position: relative; padding-left: 19pt; margin: 0 0 7pt; }}
.body li::before {{ content: '•'; position: absolute; left: 4pt; color: #fff; }}
.body b {{ color: {GOLD2}; }}
.spine {{ left: 433.7pt; width: 25.5pt; top: 0; height: {H}pt; }}
.sp {{ position: absolute; transform-origin: left top; transform: rotate(-90deg); white-space: nowrap; }}
.spt {{ left: 4.6pt; top: 486pt; width: 350pt; text-align: center; font: 700 19.5pt/1 CG; color: {GOLD}; letter-spacing: .4pt; }}
.spa {{ left: 7pt; top: 552pt; width: 80pt; text-align: center; font: 11pt/1 N; color: #fff; }}
</style></head><body lang="sr-Latn">
<div class="f author">Andrej Popović</div>
<div class="f t t1">REČI</div><div class="f t t2">KOJE</div><div class="f t t3">PRODAJU</div>
<div class="f sub">TAJNE UBEĐIVANJA ZA ONE KOJI ŽELE DA OSVOJE<br>POVERENJE LJUDI I PRETVORE GA U PRIHOD</div>
<div class="f pub">IZDAVAČKA KUĆA ZLATNI KLJUČ</div>
<div class="b bt">REČI KOJE<br>PRODAJU</div>
<div class="body"><p>Posebno za ljude koji žele prave rezultate u prodaji! Kako da prodaješ samouvereno, a da ne zvučiš nametljivo, uz sistem T.R.U.S.T. Evo kako će ti naša knjiga pomoći:</p>
<ul><li><b>Kraj odbijanja:</b> Nauči kako da vodiš razgovore u kojima ljudi sami pitaju za tvoj proizvod, umesto da ih ti juriš.</li>
<li><b>Samopouzdanje na svakom sastanku:</b> Otkrij prave reči kojima ćeš predstaviti priliku, a da ne osećaš nelagodu ili neprijatnost.</li>
<li><b>Čuvaš prijateljstva:</b> Izgradi posao, a da svaku kafu sa prijateljem ne pretvoriš u nespretan pokušaj prodaje.</li>
<li><b>Sistem koji se lako prati:</b> Primeni korak po korak metod T.R.U.S.T., napravljen posebno za ljude kojima je ljudski kontakt draži od agresivnih taktika.</li>
<li><b>Više vremena za tebe:</b> Automatizuj privlačenje pravih ljudi, da bi imao vremena za porodicu i za sebe.</li></ul></div>
<div class="spine"><div class="sp spt">REČI KOJE PRODAJU</div><div class="sp spa">Andrej Popović</div></div>
</body></html>"""
ov = PdfReader(io.BytesIO(HTML(string=html, base_url=D).write_pdf())).pages[0]
base = PdfReader(io.BytesIO(bio.getvalue())).pages[0]
base.merge_page(ov)
w = PdfWriter(); w.add_page(base); w.write(f'{D}/out/cover_rs_raw.pdf'); print('ok')
