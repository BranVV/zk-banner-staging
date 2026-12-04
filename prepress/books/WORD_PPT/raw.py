import fitz,sys
d=fitz.open('bg.pdf')
for pno in map(int,sys.argv[1:]):
    print('=== page',pno)
    for b in d[pno-1].get_text('dict')['blocks']:
        if b['type']==1: print('IMG',[round(v) for v in b['bbox']]); continue
        for l in b['lines']:
            sp=[s for s in l['spans'] if s['text']]
            if not sp: continue
            t=''.join(('*' if 'Bold' in s['font'] else '')+s['text']+('*' if 'Bold' in s['font'] else '') for s in sp)
            print(round(l['bbox'][0]),round(l['bbox'][1]),round(l['bbox'][2]),sp[0]['font'][8:],sp[0]['size'],t[:90])
