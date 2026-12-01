"""Сменя дългото тире (—) с късо (–) в текста на PDF, без да мести реда: след глифа се добавя
отместване = разликата в ширината. Само за шрифтове, които имат и двата глифа."""
import pikepdf, re, sys
from pikepdf import Operator as Op, String, Array
src,dst=sys.argv[1],sys.argv[2]
p=pikepdf.open(src)
def widths(f):
    d=f.DescendantFonts[0]; W=d.get('/W',[]); dw=float(d.get('/DW',1000)); m={}
    i=0
    while i<len(W):
        c=int(W[i]); nx=W[i+1]
        if isinstance(nx,pikepdf.Array):
            for k,w in enumerate(nx): m[c+k]=float(w)
            i+=2
        else:
            for c2 in range(c,int(nx)+1): m[c2]=float(W[i+2])
            i+=3
    return m,dw
info={}
for pg in p.pages:
    for name,f in pg.Resources.get('/Font',{}).items():
        tu=f.get('/ToUnicode')
        if tu is None: continue
        cm=tu.read_bytes().decode('latin1')
        em=re.findall(r'<([0-9A-Fa-f]{4})>\s*<2014>',cm); en=re.findall(r'<([0-9A-Fa-f]{4})>\s*<2013>',cm)
        if em and en:
            m,dw=widths(f); e,n=int(em[0],16),int(en[0],16)
            info[f.objgen]=(e.to_bytes(2,'big'),n.to_bytes(2,'big'),m.get(e,dw)-m.get(n,dw))
cnt=0; left=0
def fix_string(bs, e, n, diff):
    # връща списък елементи за TJ
    out=[]; cur=b''
    for i in range(0,len(bs),2):
        g=bs[i:i+2]
        if g==e:
            cur+=n; out.append(String(cur)); out.append(-diff); cur=b''
        else: cur+=g
    if cur: out.append(String(cur))
    return out
for pg in p.pages:
    fmap={name:f.objgen for name,f in pg.Resources.get('/Font',{}).items()}
    pg.contents_coalesce()
    ops=pikepdf.parse_content_stream(pg.obj.Contents); out=[]; cur=None
    for operands,op in ops:
        o=str(op)
        if o=='Tf': cur=fmap.get(str(operands[0]))
        if cur in info and o in('Tj','TJ'):
            e,n,diff=info[cur]; arr=[]
            items=[operands[0]] if o=='Tj' else list(operands[0])
            changed=False
            for it in items:
                if isinstance(it,pikepdf.String) and e in bytes(it):
                    b=bytes(it)
                    # само на четни позиции
                    if any(b[i:i+2]==e for i in range(0,len(b),2)):
                        k=sum(1 for i in range(0,len(b),2) if b[i:i+2]==e); cnt+=k
                        arr+=fix_string(b,e,n,diff); changed=True; continue
                arr.append(it)
            if changed: out.append(([Array(arr)],Op('TJ'))); continue
        out.append((operands,op))
    pg.obj.Contents=p.make_stream(pikepdf.unparse_content_stream(out))
p.save(dst); print('swapped',cnt)
