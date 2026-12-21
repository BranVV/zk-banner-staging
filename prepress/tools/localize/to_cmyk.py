"""Post-process: всички RGB/Gray цветови команди в текста и векторите -> DeviceCMYK.
Неутрални цветове (r=g=b) -> само K (0 0 0 K). Цветни -> наивно CMYK с GCR.
Страницирането не се пипа. Сивите снимки остават DeviceGray (печатат само на K плаката).
--icc (за корици): цветните минават през FOGRA39 като растера (cmyk_gcr в cover.py), иначе
вектор и снимка с „един и същ“ RGB излизат различни на печат (гръбче зелено, лента синя, 21.12.2026)."""
import sys, pikepdf
from pikepdf import Operator as Op

ICC = '--icc' in sys.argv
_T = None

def icc(r, g, b):
    global _T
    from PIL import Image, ImageCms
    if _T is None:
        _T = ImageCms.buildTransform('/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/sRGB.icc',
                                     '/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc',
                                     'RGB', 'CMYK', renderingIntent=ImageCms.Intent.PERCEPTUAL)
    px = ImageCms.applyTransform(Image.new('RGB', (1, 1), tuple(round(x * 255) for x in (r, g, b))), _T).getpixel((0, 0))
    return [round(v / 255, 4) for v in px]

def cmyk(r,g,b):
    r,g,b=float(r),float(g),float(b)
    if abs(r-g)<0.004 and abs(g-b)<0.004:
        return [0,0,0,round(1-r,4)]
    if ICC: return icc(r, g, b)
    k=1-max(r,g,b)
    if k>=1: return [0,0,0,1]
    return [round((1-x-k)/(1-k),4) for x in (r,g,b)]+[round(k,4)]

def conv(obj, seen):
    if obj.objgen in seen: return 0
    seen.add(obj.objgen)
    n=0; out=[]
    for ops,op in pikepdf.parse_content_stream(obj):
        o=str(op)
        if o in('rg','RG'):
            out.append((cmyk(*ops), Op('k' if o=='rg' else 'K'))); n+=1
        elif o in('g','G'):
            out.append(([0,0,0,round(1-float(ops[0]),4)], Op('k' if o=='g' else 'K'))); n+=1
        else: out.append((ops,op))
    obj.write(pikepdf.unparse_content_stream(out))
    res=obj.get('/Resources')
    if res is not None and '/XObject' in res:
        for x in res.XObject.values():
            if x.get('/Subtype')=='/Form': n+=conv(x,seen)
    return n

src,dst=[a for a in sys.argv[1:] if not a.startswith('--')][:2]
p=pikepdf.open(src, allow_overwriting_input=True); seen=set(); n=0
for pg in p.pages:
    pg.contents_coalesce(); n+=conv(pg.obj.Contents, seen)
    res=pg.obj.get('/Resources')
    if res is not None and '/XObject' in res:
        for x in res.XObject.values():
            if x.get('/Subtype')=='/Form': n+=conv(x,seen)
p.save(dst); print(dst, 'converted ops:', n)
