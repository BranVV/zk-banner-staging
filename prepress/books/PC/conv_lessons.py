"""docx (книга с уроци: LessonKicker/Heading 1/SmallText/StepText/NoteText/TOCLine) -> out/blocks.json + out/img (сиви)
python3 conv_lessons.py src/ms.docx"""
import sys, re, json, os, io, html
import docx
from docx.oxml.ns import qn
from PIL import Image, ImageOps

SRC = sys.argv[1] if len(sys.argv) > 1 else 'src/ms.docx'
os.makedirs('out/img', exist_ok=True)
d = docx.Document(SRC)
rels = d.part.rels

def runs(p):
    out = []
    for r in p.runs:
        t = html.escape(r.text)
        if not t: continue
        out.append((bool(r.bold), t))
    # сливане на съседни runs с еднакъв болд
    m = []
    for b, t in out:
        if m and m[-1][0] == b: m[-1] = (b, m[-1][1] + t)
        else: m.append((b, t))
    return ''.join(f'<b>{t}</b>' if b and t.strip() else t for b, t in m).strip()

def gray(blob, name):
    im = Image.open(io.BytesIO(blob))
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    g = im.convert('L')
    # контраст за печат само с K: светлосините фонове остават лек тон, тъмните линии стават черни
    g = ImageOps.autocontrast(g, cutoff=(0.3, 0))
    lut = [min(255, max(0, int(255 * ((v / 255) ** 1.35)))) for v in range(256)]
    lut = [255 if v > 246 else x for v, x in enumerate(lut)]
    g = g.point(lut)
    g.save(f'out/img/{name}.png', optimize=True)
    return g.size

blocks = []; n = 0
for p in d.paragraphs:
    st = p.style.name
    pics = p._p.xpath('.//a:blip')
    for b in pics:
        rid = b.get(qn('r:embed')); part = rels[rid].target_part
        n += 1; name = f'i{n:03d}'
        w, h = gray(part.blob, name)
        blocks.append({'t': 'img', 'src': f'img/{name}.png', 'w': w, 'h': h})
    tx = runs(p)
    if not re.sub(r'<[^>]+>', '', tx).strip(): continue
    blocks.append({'t': st, 'x': tx})
json.dump(blocks, open('out/blocks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(blocks), 'blocks', n, 'images')
