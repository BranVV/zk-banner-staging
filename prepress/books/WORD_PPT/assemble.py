import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
MM=72/25.4; v=sys.argv[1]; body=sys.argv[2]
w=PdfWriter()
for p in PdfReader(body).pages: w.add_page(p)
ad=PdfReader('out/ad160.pdf').pages[0]
ad.trimbox=RectangleObject([5*MM,5*MM,153*MM,215*MM]); ad.bleedbox=ad.mediabox
w.add_page(ad)
w.write(f'out/WORD_RS_160_raw_{v}.pdf'); print(len(w.pages))
