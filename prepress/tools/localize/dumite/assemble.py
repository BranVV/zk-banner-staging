"""Тяло (158 стр.) + бонус (стр. 159) + реклама (стр. 160) -> out/Dumite_RS_160_vNN_rgb.pdf с TrimBox/BleedBox на всяка страница."""
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
D = '/home/claude/dumite'; MM = 72 / 25.4; V = sys.argv[1]
w = PdfWriter()
for pg in PdfReader(f'{D}/out/rs_body.pdf').pages: w.add_page(pg)
w.add_page(PdfReader(f'{D}/out/bonus159.pdf').pages[0])
w.add_page(PdfReader(f'{D}/out/ad160.pdf').pages[0])
for pg in w.pages:
    pg.mediabox = RectangleObject([0, 0, 158 * MM, 220 * MM])
    pg.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM]); pg.bleedbox = pg.mediabox; pg.cropbox = pg.mediabox
w.add_metadata({'/Title': 'Reči koje prodaju', '/Author': 'Izdavačka kuća Zlatni Ključ'})
out = f'{D}/out/Dumite_RS_160_{V}_rgb.pdf'; w.write(out); print(out, len(w.pages))
