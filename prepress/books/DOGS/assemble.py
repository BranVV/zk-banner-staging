"""Сглобяване: тяло (out/vSUF.pdf) + стр. 160/161 -> CMYK -> preflight. python3 assemble.py SUF vNN"""
import sys, subprocess, os
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject
MM = 72 / 25.4; SUF, V = sys.argv[1], sys.argv[2]
T = '/home/claude/zk-banner-staging/prepress/tools/localize'
body = PdfReader(f'out/v{SUF}.pdf'); N = len(body.pages)
ins = {N - 3: PdfReader('p160.pdf').pages[0], N - 2: PdfReader('p161.pdf').pages[0]}
w = PdfWriter()
for i, p in enumerate(body.pages):
    if i in ins:
        p = ins[i]; p.mediabox = RectangleObject([0, 0, 158 * MM, 220 * MM]); p.bleedbox = p.mediabox
        p.trimbox = RectangleObject([5 * MM, 5 * MM, 153 * MM, 215 * MM])
    w.add_page(p)
w.add_metadata({'/Title': 'Щастливо куче, щастлив стопанин'})
name = f'DOGS_BG_{N}_PROBEN_NABOR_{V}.pdf'
w.write(f'out/_asm_{name}')
subprocess.run(['python3', f'{T}/to_cmyk.py', f'out/_asm_{name}', f'out/{name}'], check=True)
env = dict(os.environ, PREFLIGHT_TITLE='Щастливо куче, щастлив стопанин', PREFLIGHT_ISBN='978-619-7808-51-3', PREFLIGHT_BONUS='1lTLD-WyG64PnEnINpKVXFg1nDkJYVfj6',
           PREFLIGHT_AD='dogs.zlatenkluch.eu/course-sales-page,utm_source=book,utm_campaign=DOGS_BG')
r = subprocess.run(['python3', f'{T}/preflight.py', f'out/{name}', 'bg', f'out/v{SUF}.html'], capture_output=True, text=True, env=env, cwd='.')
open(f'out/{name[:-4]}.preflight.md', 'w').write(r.stdout + r.stderr); print(r.stdout[-6000:], r.stderr[-2000:])
