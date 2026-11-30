import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
MM = 72 / 25.4
L, V = sys.argv[1], sys.argv[2]
body = PdfReader(f'out/v3_{L}.pdf')
b160 = PdfReader(f'p160/mebeli_bonus160_{L}.pdf').pages[0]
a161 = PdfReader(f'p161/ad161_{L}.pdf').pages[0]
w = PdfWriter()
for i, p in enumerate(body.pages):
    if i == 159: p = b160
    elif i == 160: p = a161
    if i in (159, 160):
        p.mediabox = RectangleObject([0, 0, 158 * MM, 220 * MM]); p.bleedbox = p.mediabox
        p.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM])
    w.add_page(p)
w.add_metadata({'/Title': body.metadata.get('/Title', '')})
out = f'deliver/MEBELI_{L.upper()}_162_PROBEN_NABOR_{V}.pdf'
w.write(out); print(out, len(w.pages))
