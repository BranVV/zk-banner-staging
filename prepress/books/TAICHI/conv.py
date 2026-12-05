"""docx (Тай чи на стол) -> out/blocks.json + out/img (сиви). Параграфи и таблици в реда на документа."""
import sys, re, json, os, io, html
import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image, ImageOps
SRC = sys.argv[1] if len(sys.argv) > 1 else 'src/ms.docx'
os.makedirs('out/img', exist_ok=True)
d = docx.Document(SRC); rels = d.part.rels
def runs(p):
    m = []
    for r in p.runs:
        t = html.escape(r.text)
        if not t: continue
        b = bool(r.bold)
        if m and m[-1][0] == b: m[-1] = (b, m[-1][1] + t)
        else: m.append((b, t))
    return ''.join(f'<b>{t}</b>' if b and t.strip() else t for b, t in m).strip()
seen = {}
def gray(rid):
    part = rels[rid].target_part; key = part.partname
    if key in seen: return seen[key]
    im = Image.open(io.BytesIO(part.blob))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    g = im.convert('L')
    name = os.path.basename(str(key)).split('.')[0]
    g.save(f'out/img/{name}.png', optimize=True)
    seen[key] = (f'img/{name}.png', g.size[0], g.size[1], name); return seen[key]
def para(p, out, cell=False):
    for b in p._p.xpath('.//a:blip'):
        src, w, h, name = gray(b.get(qn('r:embed')))
        out.append({'t': 'img', 'src': src, 'w': w, 'h': h, 'name': name})
    tx = runs(p)
    if not tx.strip():   # текст извън w:r (напр. в w:ins/smartTag) - python-docx не го дава в p.runs
        tx = html.escape(''.join(t.text or '' for t in p._p.iter(qn('w:t'))).strip())
    if re.sub(r'<[^>]+>', '', tx).strip(): out.append({'t': p.style.name, 'x': tx})
blocks = []
for el in d.element.body.iterchildren():
    if el.tag == qn('w:p'): para(Paragraph(el, d), blocks)
    elif el.tag == qn('w:tbl'):
        t = Table(el, d); rows = []
        for r in t.rows:
            row = []
            for c in r.cells:
                cb = []
                for p in c.paragraphs: para(p, cb, True)
                row.append(cb)
            rows.append(row)
        blocks.append({'t': 'table', 'rows': rows})
json.dump(blocks, open('out/blocks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(blocks), 'blocks', len(seen), 'images')
