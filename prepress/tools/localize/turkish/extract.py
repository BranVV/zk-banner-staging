import pymupdf as fitz, json, re, sys
d=fitz.open('bg.pdf')
def cls(s):
    f,z=s['font'],round(s['size'],1)
    if 'Semibold' in f and z>=20: return 'H1'
    if 'Extrabold' in f and z>=17: return 'H1b'
    if 'Black' in f: return 'BLK'
    if 'Light' in f and z>=14: return 'H2'
    if 'Bold' in f or 'Extrabold' in f: return 'b'
    if 'Italic' in f: return 'i'
    return 'r'
out=[]
for pno in range(len(d)):
    p=d[pno]; W=p.rect
    boxes=[dr['rect'] for dr in p.get_drawings() if dr.get('fill') and dr['rect'].width>100 and dr['rect'].height>15 and dr['fill']!=(1,1,1)]
    imgs=[]
    for im in p.get_image_info(xrefs=True):
        r=fitz.Rect(im['bbox']); imgs.append({'xref':im['xref'],'bbox':[round(x) for x in r]})
    blocks=[]
    for b in p.get_text('dict')['blocks']:
        if b['type']!=0: continue
        bb=fitz.Rect(b['bbox'])
        inbox=any(r.contains(bb) or (r & bb).get_area()>0.6*bb.get_area() for r in boxes)
        lines=[]
        for l in b['lines']:
            runs=[(cls(s),s['text']) for s in l['spans'] if s['text']]
            if runs: lines.append(runs)
        if not lines: continue
        txt=''.join(t for l in lines for c,t in l).strip()
        if re.fullmatch(r'\d{1,3}',txt) and bb.y0>W.height-60: continue  # page number
        blocks.append({'bbox':[round(x) for x in bb],'box':inbox,'lines':lines})
    out.append({'p':pno+1,'imgs':imgs,'boxes':[[round(x) for x in r] for r in boxes],'blocks':blocks})
json.dump(out,open('raw.json','w'),ensure_ascii=False)
