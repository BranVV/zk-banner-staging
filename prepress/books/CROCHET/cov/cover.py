"""Корица BG „Плетене на една кука за начинаещи“: 315x220 мм (5 + 148 задна + 9 гръб + 148 лице + 5), CMYK. ISBN env -> баркод; без ISBN - бяло място."""
import fitz,subprocess,os,numpy as np
from PIL import Image,ImageCms
from weasyprint import HTML
MM=72/25.4;DPI=300;PX=lambda m:round(m/25.4*DPI)
PU='rgb(75,35,66)';GO='rgb(196,142,28)';CR=(251,243,232)
R='/home/claude/zk-banner-staging/prepress'
T=ImageCms.buildTransform('/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/sRGB.icc','/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc','RGB','CMYK',renderingIntent=ImageCms.Intent.PERCEPTUAL)
cm=lambda im:np.asarray(ImageCms.applyTransform(im.convert('RGB'),T))
F=''.join(f'@font-face{{font-family:MO;font-weight:{w};src:url(fonts/MO-{n}.ttf)}}' for n,w in (('Regular',400),('Bold',700),('Black',900)))
STEP=[('С','Старт','избираш куката и преждата и правиш първите си бримки'),('Т','Техника','научаваш 12-те основни техники една по една'),('Е','Елементи','плетеш квадрати, кръгове, мотиви и кантове'),('П','Проекти','изплиташ 20 проекта, от разделител за книга до бебешко одеяло'),('И','Измисляне','четеш схеми и създаваш свои модели')]
RES=['12 основни техники с илюстрации стъпка по стъпка','20 проекта, подредени от лесен към по-сложен','Как да откриеш и поправиш грешка','Как да разчиташ схеми, включително чужди','30-дневна програма и съвети за лява ръка']
rows=''.join(f'<div class="lr"><span class="ll">{a}</span><div><b>{b}</b> - {c}</div></div>' for a,b,c in STEP)
res=''.join(f'<div class="ri"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="{GO}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>{x}</div>' for x in RES)
css=f"""{F}@page{{size:315mm 220mm;margin:0}}body{{margin:0;font-family:MO;font-feature-settings:'locl' 0;color:{PU}}} .a{{position:absolute}}
.t{{left:162mm;width:148mm;top:15mm;text-align:center;font:900 39pt/1.02 MO;text-transform:uppercase;letter-spacing:-.02em}} .t .o{{color:{GO};font-size:36.500pt}}
.s{{left:166mm;width:140mm;top:61mm;text-align:center;font:700 12.600pt/1.34 MO}}
.sp{{left:153mm;top:0;width:9mm;height:220mm;background:{PU}}}
.st{{left:57.500mm;top:105.500mm;width:200mm;height:9mm;transform:rotate(90deg);display:flex;justify-content:space-between;align-items:center;padding:0 14mm;box-sizing:border-box;white-space:nowrap;color:#fff;font:400 8pt MO;letter-spacing:.06em}} .st b{{font:900 11.500pt MO;text-transform:uppercase;letter-spacing:.02em}} .st .o{{color:rgb(232,184,80)}}
.bk{{left:16mm;width:126mm}} .bh{{top:14mm;text-align:center;font:900 16pt/1.2 MO}} .bh .o{{color:{GO}}} .bi{{top:31mm;text-align:center;font:400 10.400pt/1.42 MO}}
.box{{top:54mm;background:#fff;border-radius:3mm;padding:4mm 5mm 2.500mm;box-sizing:border-box}} .lt{{font:900 12pt MO;letter-spacing:.05em;text-align:center;margin-bottom:2.500mm}}
.lr{{display:flex;gap:3mm;align-items:center;font:400 10pt/1.3 MO;margin-bottom:2.100mm}} .ll{{flex:none;width:8mm;height:8mm;border-radius:50%;background:{PU};color:#fff;font:900 12pt/8mm MO;text-align:center}}
.rh{{top:131mm;text-align:center;font:900 12pt MO;letter-spacing:.05em}} .rl{{left:22mm;width:120mm;top:139mm}} .ri{{display:flex;gap:2.400mm;align-items:center;font:700 10.400pt/1.25 MO;margin-bottom:1.700mm}} .ri svg{{width:5mm;height:5mm;flex:none}}"""
html=f"""<!doctype html><html lang="bg"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="a t">Плетене на<br>една кука<br><span class="o">за начинаещи</span></div>
<div class="a s">Овладей 12 основни техники на плетене<br>и изплети първите си 20 проекта<br>със системата С.Т.Е.П.И.</div>
<div class="a sp"></div><div class="a st"><span>ЗЛАТЕН КЛЮЧ</span><b>Плетене на една кука <span class="o">за начинаещи</span></b><span>С.Т.Е.П.И.</span></div>
<div class="a bk bh">Една кука, едно кълбо прежда<br><span class="o">и ясни стъпки от първата бримка</span></div>
<div class="a bk bi">Ако видеата в интернет са твърде бързи, а схемите ти изглеждат като китайски, започни оттук. Книгата те води бавно и подредено, дори никога да не си държал/а кука.</div>
<div class="a bk box"><div class="lt">СИСТЕМАТА С.Т.Е.П.И.</div>{rows}</div>
<div class="a bk rh">КАКВО ЩЕ НАМЕРИШ ВЪТРЕ</div><div class="a rl">{res}</div></body></html>"""
open('out/cover.html','w').write(html);HTML('out/cover.html',base_url='.').write_pdf('out/text.pdf')
W,H=PX(315),PX(220);bg=Image.new('RGB',(W,H),CR)
art=Image.open('../gen/CROCHET_BG_COVERART_flat.png').convert('RGB');fw=W-PX(162);art=art.resize((fw,round(art.height*fw/art.width)),Image.LANCZOS)
SH=PX(19); from PIL import ImageFilter,ImageOps
top=ImageOps.flip(art.crop((0,0,fw,SH))); bg.paste(top,(PX(162),0)); bg.paste(art.crop((0,0,fw,H-SH)),(PX(162),SH))
z=bg.crop((PX(162),0,W,SH*2)).filter(ImageFilter.GaussianBlur(40)); bg.paste(z.crop((0,0,fw,int(SH*1.6))),(PX(162),0))
Image.fromarray(cm(bg),'CMYK').save('out/bg.jpg',quality=95,dpi=(DPI,DPI))
d=fitz.open();p=d.new_page(width=315*MM,height=220*MM);p.insert_image(p.rect,filename='out/bg.jpg');p.show_pdf_page(p.rect,fitz.open('out/text.pdf'),0)
l=Image.open(R+'/brand/ZK_logo_vertical_gold_transparent.png');l=l.resize((l.width*2,l.height*2),Image.LANCZOS);al=np.array(l.getchannel('A'));h,w=al.shape
pm=fitz.Pixmap(fitz.csCMYK,w,h,np.dstack([cm(l),al]).astype('uint8').tobytes(),True);LW=36*MM;X=46*MM-LW/2;Y=181*MM;p.insert_image(fitz.Rect(X,Y,X+LW,Y+LW*h/w),pixmap=pm)
I=os.environ.get('ISBN')
if I:
    subprocess.run(['python3',R+'/tools/barcode.py',I,'out/bc.pdf'],check=True);b=fitz.open('out/bc.pdf');r=b[0].rect;p.show_pdf_page(fitz.Rect(98*MM,181*MM,98*MM+r.width,181*MM+r.height),b,0)
p.set_trimbox(fitz.Rect(5*MM,5*MM,310*MM,215*MM));d.save('out/raw.pdf',deflate=True)
subprocess.run(['python3',R+'/tools/localize/to_cmyk.py','out/raw.pdf','out/Cover_CROCHET_BG_print_5mm_bleed.pdf','--icc'],check=True)
