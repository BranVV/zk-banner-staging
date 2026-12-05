import pymupdf as fitz, sys
d=fitz.open('/home/claude/dumite/src/body_bg.pdf')
for pn in map(int,sys.argv[1].split(',')):
    p=d[pn-1]
    for b in p.get_text('dict')['blocks']:
        if b['type']==1: print(pn,'IMG',[round(x) for x in b['bbox']]); continue
        for l in b['lines']:
            sp=[s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            sz=max(s['size'] for s in sp); bold=sum(len(s['text']) for s in sp if 'Bold' in s['font'])/max(1,sum(len(s['text']) for s in sp))
            t=''.join(s['text'] for s in l['spans'])
            print(pn, round(sz,1), 'B' if bold>0.9 else ('b' if bold>0 else ' '), round(l['bbox'][0]), round(l['bbox'][2]), round(l['bbox'][1]), t[:90])
    # drawings
    dr=p.get_drawings()
    if dr: print(pn,'DRAW',len(dr),[ (d['rect'].x0//1,d['rect'].y0//1,d['rect'].x1//1,d['rect'].y1//1) for d in dr[:6]])
