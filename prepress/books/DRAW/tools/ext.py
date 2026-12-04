"""Просто нарисувай: структура от BG PDF (InDesign) -> blocks_bg.json + img/.
Типове: part (Extrabold 18), ex (Extrabold 14, упражнение между две линии), sub (Bold 14, „ЧАСТ N.“ вътре в упражнение),
sec (Light 14, стъпка/секция), bh (изцяло удебелен ред 11 pt), p, bul, num, img."""
import fitz, json, re, collections, os
d = fitz.open('bg.pdf'); os.makedirs('img', exist_ok=True)
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
blocks = []; PREV = None
for pno in range(5, 159):
    pg = d[pno-1]; items = []
    for b in pg.get_text('dict')['blocks']:
        if b['type'] == 1: continue
        for l in b['lines']:
            sp = [s for s in l['spans'] if s['text']]
            if not sp: continue
            raw = ''.join(s['text'] for s in sp)
            if not raw.strip(): continue
            if round(sp[0]['size']) == 10 and l['bbox'][1] > 560 and raw.strip().isdigit(): continue
            items.append(('line', l['bbox'][1], l, sp))
    for info in pg.get_image_info(xrefs=True):
        items.append(('img', info['bbox'][1], info))
    items.sort(key=lambda i: i[1])
    lines = [i for i in items if i[0] == 'line']
    left = min((i[2]['bbox'][0] for i in lines if round(i[3][0]['size']) == 11), default=57)
    for it in items:
        if it[0] == 'img':
            info = it[2]; bb = info['bbox']; x = info['xref']
            fn = f'img/p{pno:03d}_{x}.png'
            if not os.path.exists(fn):
                pix = fitz.Pixmap(d, x)
                if pix.n - pix.alpha >= 4: pix = fitz.Pixmap(fitz.csRGB, pix)
                pix.save(fn)
            blocks.append(dict(t='img', xref=x, w=round(bb[2]-bb[0],1), h=round(bb[3]-bb[1],1), page=pno, y=round(bb[1]), f=fn)); PREV=None; continue
        l, sp = it[2], it[3]
        f = sp[0]['font']; sz = round(sp[0]['size']); raw = ''.join(s['text'] for s in sp)
        mk = ''
        for s in sp:
            t = esc(s['text'])
            if 'Bold' in s['font'] and sz == 11 and t.strip(): mk += '<b>'+t+'</b>'
            else: mk += t
        mk = mk.replace('</b><b>', '')
        x0 = l['bbox'][0]; y = l['bbox'][1]
        allbold = all(('Bold' in s['font']) or not s['text'].strip() for s in sp)
        st = raw.lstrip()
        if re.fullmatch(r'[•\s]+', raw): ty = 'dots'
        elif 'Extrabold' in f and sz == 18: ty = 'part'
        elif 'Extrabold' in f and sz == 14: ty = 'ex'
        elif 'Bold' in f and sz == 14: ty = 'sub'
        elif 'Light' in f and sz == 14: ty = 'sec'
        elif st.startswith('•'): ty = 'bul'
        elif PREV and PREV[0] == pno and y-PREV[1] <= 16.6 and PREV[2] in ('p','bul','num','bh') and not re.match(r'^\d+\.\s', st) and not (allbold and PREV[2]!='bh' and x0 > left+8):
            ty = 'cont'
        elif allbold: ty = 'bh'
        elif x0 > left+8: ty = 'p'
        else: ty = 'cont'
        blocks.append(dict(t=ty, x=mk, raw=raw, page=pno, y=round(y), x0=round(x0-left)))
        PREV = (pno, y, ty if ty != 'cont' else (PREV[2] if PREV else 'p'))
def joinx(a, b):
    a = a.rstrip()
    if a.endswith('\xad'): return a[:-1]+b.lstrip()
    if a.endswith('\xad</b>') and b.lstrip().startswith('<b>'): return a[:-5]+b.lstrip()[3:]
    return a+' '+b.lstrip()
out = []
for b in blocks:
    if b['t'] == 'img': out.append(b); continue
    t = b['t']
    if t == 'cont' and out and out[-1]['t'] in ('p','bul','num','bh'):
        out[-1]['x'] = joinx(out[-1]['x'], b['x']); out[-1]['y'] = b['y']; continue
    if t in ('part','ex','sub','sec') and out and out[-1]['t'] == t and out[-1]['page'] == b['page'] and b['y']-out[-1]['y'] < 26:
        out[-1]['x'] = joinx(out[-1]['x'], b['x']); out[-1]['y'] = b['y']; continue
    nb = dict(t=('p' if t=='cont' else t), x=b['x'], page=b['page'], y=b['y'])
    if t == 'dots': nb['x'] = ' '.join(b['raw'].split()); nb['x0'] = b['x0']
    if t == 'cont': nb['cont'] = 1
    if nb['t'] == 'p' and re.match(r'^\s*\d+\.\s', b['raw']): nb['t'] = 'num'
    out.append(nb)
fin = []
for b in out:
    if b.get('cont') and fin and fin[-1]['t'] in ('p','bul','num'):
        fin[-1]['x'] = joinx(fin[-1]['x'], b['x']); continue
    fin.append(b)
for b in fin:
    if 'x' in b and b['t'] != 'dots':
        x = b['x'].replace('\xad', '').replace('\t', ' ')
        x = re.sub(r'^\s*(<b>)?\s*•\s*', r'\1', x)
        x = re.sub(r'\s+', ' ', x).replace('<b> ', ' <b>').replace(' </b>', '</b> ').strip()
        x = x.replace('—', '-').replace('–', '-')
        b['x'] = x
for b in fin:
    if b['t']=='bh' and re.sub(r'<b>.*?</b>','',b['x']).strip(): b['t']='p'
json.dump(fin, open('blocks_bg.json','w'), ensure_ascii=False, indent=0)
print(len(fin), collections.Counter(b['t'] for b in fin))
