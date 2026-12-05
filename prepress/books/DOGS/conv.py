"""docx (Щастливо куче, щастлив стопанин) -> out/blocks.json + out/img (сиви).
Параграфи и таблици в реда на документа; списъците от numbering.xml: li = 'bullet' | 'decimal' (+ n = пореден номер)."""
import sys, re, json, os, io, html
import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image
SRC = sys.argv[1] if len(sys.argv) > 1 else 'src/ms.docx'
os.makedirs('out/img', exist_ok=True)
d = docx.Document(SRC); rels = d.part.rels
# numbering: numId -> abstract -> lvl -> fmt
NUM = d.part.numbering_part.element
absfmt = {}
for a in NUM.findall(qn('w:abstractNum')):
    aid = a.get(qn('w:abstractNumId')); absfmt[aid] = {}
    for l in a.findall(qn('w:lvl')):
        f = l.find(qn('w:numFmt')); absfmt[aid][l.get(qn('w:ilvl'))] = f.get(qn('w:val')) if f is not None else 'bullet'
numabs = {n.get(qn('w:numId')): n.find(qn('w:abstractNumId')).get(qn('w:val')) for n in NUM.findall(qn('w:num'))}
def bold_run(r, p):
    if r.bold is not None: return r.bold
    if r.style is not None and r.style.font.bold: return True
    return bool(p.style.font.bold)
def runs(p):
    m = []
    for r in p.runs:
        t = html.escape(r.text)
        if not t: continue
        b = bold_run(r, p)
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
    g = im.convert('L'); name = os.path.basename(str(key)).split('.')[0]
    g.save(f'out/img/{name}.png', optimize=True)
    seen[key] = (f'img/{name}.png', g.size[0], g.size[1], name); return seen[key]
cnt = {}
def para(p, out):
    for b in p._p.xpath('.//a:blip'):
        src, w, h, name = gray(b.get(qn('r:embed')))
        out.append({'t': 'img', 'src': src, 'w': w, 'h': h, 'name': name})
    tx = runs(p)
    if not re.sub(r'<[^>]+>', '', tx).strip(): return
    blk = {'t': p.style.name, 'x': tx}
    np_ = p._p.find('.//' + qn('w:numPr'))
    if np_ is not None:
        nid = np_.find(qn('w:numId')).get(qn('w:val')); il = np_.find(qn('w:ilvl')); il = il.get(qn('w:val')) if il is not None else '0'
        fmt = absfmt.get(numabs.get(nid, ''), {}).get(il, 'bullet')
        blk['li'] = 'bullet' if fmt == 'bullet' else 'decimal'; blk['lvl'] = int(il); blk['nid'] = nid
        if blk['li'] == 'decimal':
            cnt[(nid, il)] = cnt.get((nid, il), 0) + 1; blk['n'] = cnt[(nid, il)]
    out.append(blk)
blocks = []
for el in d.element.body.iterchildren():
    if el.tag == qn('w:p'): para(Paragraph(el, d), blocks)
    elif el.tag == qn('w:tbl'):
        t = Table(el, d); rows = []
        for r in t.rows:
            row = []
            for c in r.cells:
                cb = []
                for p in c.paragraphs: para(p, cb)
                row.append(cb)
            rows.append(row)
        blocks.append({'t': 'table', 'rows': rows})
json.dump(blocks, open('out/blocks.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(blocks), 'blocks', len(seen), 'images')
