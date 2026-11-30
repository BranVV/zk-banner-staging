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
    N = len(body.pages)  # 162 (BG/RO) или 160 (RS): бонусът и рекламата са 3-та и 2-ра отзад
    if i == N - 3: p = b160
    elif i == N - 2: p = a161
    if i in (N - 3, N - 2):
        p.mediabox = RectangleObject([0, 0, 158 * MM, 220 * MM]); p.bleedbox = p.mediabox
        p.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM])
    w.add_page(p)
w.add_metadata({'/Title': body.metadata.get('/Title', '')})
name = f'MEBELI_{L.upper()}_{len(body.pages)}_PROBEN_NABOR_{V}.pdf'
w.write(f'out/_asm_{name}')
# Към deliver/ се стига само през deliver.py: CMYK + предпечатна проверка (preflight.py)
import subprocess; sys.exit(subprocess.run(['python3', 'deliver.py', f'out/_asm_{name}', L, f'out/v3_{L}.html', name]).returncode)
