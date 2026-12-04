import fitz, json, re
d=fitz.open('bg.pdf')
blocks=[]  # dict(t=type, x=text/markup, page)
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
imgn=0
PREV=None
for pno in range(5, 161):   # стр. 4..160 (0-based 3..159)
    pg=d[pno-1]; items=[]
    for b in pg.get_text('dict')['blocks']:
        if b['type']==1:
            continue
        for l in b['lines']:
            sp=[s for s in l['spans'] if s['text']]
            if not sp: continue
            if sp[0]['size']==10.0 and l['bbox'][1]>560 and ''.join(s['text'] for s in sp).strip().isdigit(): continue
            items.append(('line',l['bbox'][1],l,sp))
    # images via get_images with bbox
    imgs=[]
    for info in pg.get_image_info(xrefs=True):
        imgs.append(info)
    items=[i for i in items if i[0]=='line']
    for info in imgs: items.append(('img',info['bbox'][1],info))
    items.sort(key=lambda i:i[1])
    lines=[i for i in items if i[0]=='line']
    left=min((i[2]['bbox'][0] for i in lines if i[3][0]['size']==11.0), default=57)
    for it in items:
        if it[0]=='img':
            info=it[2]; imgn+=1
            bb=info['bbox']; blocks.append(dict(t='img',xref=info['xref'],w=round(bb[2]-bb[0],1),h=round(bb[3]-bb[1],1),page=pno)); continue
        l,sp=it[2],it[3]
        f=sp[0]['font']; sz=sp[0]['size']
        raw=''.join(s['text'] for s in sp)
        mk=''
        for s in sp:
            t=esc(s['text'])
            if 'Bold' in s['font'] and sz==11.0 and t.strip(): mk+='<b>'+t+'</b>'
            elif 'Segoe' in s['font']: mk+='<span class="emo">'+t+'</span>'
            else: mk+=t
        mk=mk.replace('</b><b>','')
        x0=l['bbox'][0]; y=l['bbox'][1]
        if 'Extrabold' in f: ty='part'
        elif 'Bold' in f and sz==13.0: ty='chap'
        elif 'Light' in f and sz==13.0: ty='sec'
        elif sz==9.0: ty='small'
        else:
            st=raw.lstrip()
            allbold=all(('Bold' in s['font']) or not s['text'].strip() for s in sp)
            if st.startswith('•'): ty='bul'
            elif PREV and PREV[0]==pno and y-PREV[1]<=16.6 and PREV[2] in ('p','bul','cont','num') and not re.match(r'^\d+\.\s',st) and not allbold: ty='cont'
            elif allbold: ty='bh'
            elif x0>left+8: ty='p'
            else: ty='cont'
        blocks.append(dict(t=ty,x=mk,raw=raw,page=pno,y=round(y),x0=round(x0-left)))
        PREV=(pno,y,ty if ty!='cont' else PREV[2] if PREV else 'p')
# merge lines into paragraphs
out=[]
def joinx(a,b):
    if a.endswith('\xad'): return a[:-1]+b
    if re.search(r'[\-–]$',a.rstrip('</b>')) and not a.endswith(' '): return a+b
    return a.rstrip()+' '+b.lstrip()
prev=None
for b in blocks:
    if b['t']=='img': out.append(b); prev=None; continue
    t=b['t']
    if t=='cont' and out and out[-1]['t'] in ('p','bul','num','bh','cont0'):
        out[-1]['x']=joinx(out[-1]['x'],b['x']); continue
    if t in ('chap','sec','part','bh') and out and out[-1]['t']==t and out[-1]['page']==b['page'] and b['y']-out[-1]['y']<24:
        out[-1]['x']=joinx(out[-1]['x'],b['x']); out[-1]['y']=b['y']; continue
    if t=='cont': t='p'  # page-start continuation of a previous-page paragraph
    nb=dict(t=t,x=b['x'],page=b['page'],y=b['y'])
    if b['t']=='cont' : nb['cont']=1
    if t=='p' and re.match(r'^\s*\d+\.\s',b['raw']): nb['t']='num'
    out.append(nb)
# paragraphs continuing across pages: a 'p' with cont=1 at page top -> join to previous text block
fin=[]
for b in out:
    if b.get('cont') and fin and fin[-1]['t'] in ('p','bul','num'):
        fin[-1]['x']=joinx(fin[-1]['x'],b['x']); continue
    fin.append(b)
for b in fin:
    if 'x' in b:
        b['x']=re.sub(r'•\s*','',b['x']).replace('\t',' ').replace('\xad','').strip()
        b['x']=re.sub(r'\s+',' ',b['x'])
json.dump(fin,open('blocks_bg.json','w'),ensure_ascii=False,indent=0)
import collections;print(len(fin),collections.Counter(b['t'] for b in fin))
