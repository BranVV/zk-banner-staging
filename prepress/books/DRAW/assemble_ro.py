"""Сглобяване RO: тяло (159 стр.) + 160 бонус + 161 реклама + 162 последна (TrimBox 5,5,153,215 мм)."""
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
MM = 72/25.4; v, body = sys.argv[1], sys.argv[2]
w = PdfWriter()
for p in PdfReader(body).pages: w.add_page(p)
for f in ('out/bonus160ro.pdf', 'out/ad161ro.pdf', 'out/last162ro.pdf'):
    p = PdfReader(f).pages[0]; p.trimbox = RectangleObject([5*MM, 5*MM, 153*MM, 215*MM]); p.bleedbox = p.mediabox; w.add_page(p)
w.write(f'out/DRAW_RO_162_raw_{v}.pdf'); print(len(w.pages))
