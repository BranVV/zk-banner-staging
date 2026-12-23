"""Дребни поправки на надписи в картинките (след crop.py)."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,cv2,subprocess
def font(name,size,style=None):
    p=subprocess.run(['fc-match','-f','%{file}',name],capture_output=True,text=True).stdout
    f=ImageFont.truetype(p,size)
    return f
def txt(d,xy,s,f,anchor='lm',fill=0): d.text(xy,s,font=f,anchor=anchor,fill=fill)
P=lambda n:f'out/crop/image{n}.png'
# 4: „Горен захват“ -> „Като нож“ (в текста: 2.3. Държане на куката като нож)
i=Image.open(P(4)); d=ImageDraw.Draw(i); W,H=i.size; d.rectangle([840,590,W,H],fill=255); txt(d,(1065,630),'Като нож',font('Noto Sans:bold',54),'mm'); i.save(P(4))
# 20: ПП -> ПВП
i=Image.open(P(20)); d=ImageDraw.Draw(i); a=np.array(i); print(i.size)
y0=250+215; d.rectangle([1588,y0+5,2046,i.height],fill=255); f=font('Noto Sans:medium',34); txt(d,(1793,y0+27),'бримки. Завършен ПВП.',f,'mm'); i.save(P(20))
# 55
i=Image.open(P(55)); d=ImageDraw.Draw(i); fs=font('Noto Serif:condensed',29)
sx=1000/1500; d.rectangle([505,300+148*sx-3,549,300+190*sx+2],fill=255)
LR='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
def lora(sz,w):
    f=ImageFont.truetype(LR,sz); f.set_variation_by_axes([w]); return f
ff=lora(25,560); txt(d,(514,300+168*sx),'10',ff,'mm'); txt(d,(543.5,300+168*sx),'11',ff,'mm')
d.rectangle([950+155,60+36,950+558,60+80],fill=255); txt(d,(950+160,60+57),'Изплети контролна мостра',lora(29,480),'lm')
g=int(np.array(i)[560+90,300+130]); d.rectangle([300+140,560+108,300+372,560+196],fill=g); fb=lora(33,520)
txt(d,(300+254,560+130),'10 × 10 см =',fb,'mm',0); txt(d,(300+254,560+176),'20 бримки',fb,'mm',0); i.save(P(55))
# 70: линийката
i=Image.open(P(70)); d=ImageDraw.Draw(i); ox,oy=i.width//2-620,680-400; f=font('Noto Sans:bold',15)
d.rectangle([697+ox,404+oy,1000+ox,421+oy],fill=236)
for k in range(10): txt(d,(703.5+29.1*k+ox,413+oy),str(k),f,'mm')
txt(d,(988+ox,413+oy),'см',f,'mm')
for k,y in enumerate((443,477,512,546,580)):
    d.rectangle([648+ox,y-9+oy,662+ox,y+9+oy],fill=236); txt(d,(655+ox,y+oy),str(k),f,'mm')
i.save(P(70))
# дълги тирета -> къси
for n,(lo,hi) in {7:(20,50),109:(16,40),113:(20,50),116:(20,50),122:(12,40)}.items():
    a=np.array(Image.open(P(n))); m=(a<150).astype('uint8'); k,l,st,c=cv2.connectedComponentsWithStats(m); q=0
    for x,y,w,h,ar in st[1:]:
        if lo<=w<=hi and h<=6 and ar>.75*w*h and w/h>5:
            pad=a[max(0,y-8):y+h+8,max(0,x-6):x+w+6]
            if (pad<150).sum()>ar*1.15: continue
            bg=int(np.median(pad)); keep=int(w*.45); s=x+(w-keep)//2; row=a[y:y+h,x+w//2].copy()
            a[y-2:y+h+2,x-2:x+w+2]=bg; a[y:y+h,s:s+keep]=row[:,None]; q+=1
    Image.fromarray(a).save(P(n)); print(n,'тирета',q)

# ---------- ленти с дребен текст -> по-малко панели на ред (по-едри в книгата) ----------
def blank(v,mn): # интервали от True с дължина >= mn
    r=[];s=None
    for i,x in enumerate(list(v)+[False]):
        if x and s is None: s=i
        if not x and s is not None:
            if i-s>=mn: r.append((s,i))
            s=None
    return r
def segs(v,mn):
    b=blank(v,mn); n=len(v); cuts=[0]+[(x+y)//2 for x,y in b if x>0 and y<n]+[n]; return [(p,q) for p,q in zip(cuts,cuts[1:]) if q-p>20]
def rows(cells,out,gap=26):
    W=max(sum(c.shape[1] for c in r)+gap*(len(r)-1) for r in cells); L=[]
    for r in cells:
        h=max(c.shape[0] for c in r); R=np.full((h,W),255,'uint8'); x=(W-sum(c.shape[1] for c in r)-gap*(len(r)-1))//2
        for c in r: R[:c.shape[0],x:x+c.shape[1]]=c; x+=c.shape[1]+gap
        L+= [R,np.full((gap,W),255,'uint8')]
    Image.fromarray(np.vstack(L[:-1])).save(P(out)); print(out,W,sum(x.shape[0] for x in L))
def tr(a):
    d=a<225; y=np.where(d.sum(1)>0)[0]; x=np.where(d.sum(0)>0)[0]; return a[y[0]:y[-1]+1,x[0]:x[-1]+1]
def panels(n,top=None):
    a=np.array(Image.open(P(n))); H=a.shape[0]
    b=a[:int(H*(top or 1))]; return a,[tr(b[:,p:q]) for p,q in segs((b<200).sum(0)==0,3)]
a,c=panels(18,.985); rows([c[:2],c[2:]],18)
a,c=panels(20); rows([c[:2],c[2:]],20)
a,c=panels(40); rows([c[:3],c[3:]],40)
a,c=panels(45,.80); rows([c[:3],c[3:]],45)
a,c=panels(47,.78); bar=tr(a[582:]); w=c[0].shape[1]*3+52; bar=np.array(Image.fromarray(bar).resize((w,round(bar.shape[0]*w/bar.shape[1])),Image.LANCZOS)); rows([c[:3],c[3:],[bar]],47)
a,c=panels(53); rows([c[:2],c[2:]],53)
a,c=panels(54,.79); rows([c[:2],c[2:]],54)
a=np.array(Image.open(P(65))); R=[]
for p,q,X in ((0,396,((0,448),(449,894),(895,1332),(1333,1774))),(396,735,((0,446),(447,878),(879,1320),(1321,1774)))):
    b=a[p:q]; k=[tr(b[:,x:y]) for x,y in X]; R+=[k[:2],k[2:]]
rows(R,65)
a,c=panels(59); m=np.array(Image.open(P(59)))[:,:1344]; rows([[tr(m)],[c[2]]],59)
m=np.array(Image.open(P(102))); m=m.copy(); q=m[:,1330:1398]; print('102',np.where((q[60:140]<140).mean(0)>.8)[0]+1330, np.where((m[60:140,1400:1470]<140).mean(0)>.8)[0]+1400)
m[200:360,1376:1392]=255; rows([[tr(m[:,:1398])],[tr(m[:,1432:])]],102)
i=Image.open(P(122)); d=ImageDraw.Draw(i)
for y in (0,1):
    for x,cx in ((0,460),(1,1393)):
        d.rectangle([cx-380,536+y*622,cx+380,578+y*622],fill=255)
        d.rectangle([cx-150,245+y*618,cx+150,345+y*618],fill=255)
        g,v=[('4 групи','12 ВП*'),('8 групи','24 ВП*'),('12 групи','36 ВП*'),('16 групи','48 ВП*')][y*2+x]
        txt(d,(cx,268+y*618),g,font('DejaVu Sans:bold',46),'mm'); txt(d,(cx,322+y*618),v,font('DejaVu Sans',42),'mm')
i=i.crop((0,0,i.width,1222)); i.save(P(122))
for n in (25,29):   # само знакът, без празната рамка
    a=np.array(Image.open(P(n))); H,W_=a.shape; b=a[14:H-14,int(W_*.36):int(W_*.64)]; Image.fromarray(np.pad(tr(b),20,constant_values=255)).save(P(n))
import shutil; shutil.copy('fig75.png', P(74))
# --- 102: остатъци от стрелки между паната; 76: cm -> см
a=np.array(Image.open(P(102)).convert('L')); k=a.shape[1]/1100
x0=int(1088*k); a[int(185*k):int(245*k),x0:]=255; a[int(70*k):int(400*k),-2:]=20
a[int(655*k):int(698*k),int(306*k):int(330*k)]=255; a[int(640*k):int(715*k),int(309.5*k):int(309.5*k)+2]=20
Image.fromarray(a).save(P(102))
im=Image.open(P(76)).convert('L'); k=im.size[0]/1100; o=905/1; 
from PIL import ImageDraw as _D, ImageFont as _F
h=im.size[1]; d=_D.Draw(im); a=np.array(im); y=int(1195*k-0)-int(906*k); d.rectangle([int(440*k),y-int(6*k),int(640*k),h],fill=255)
d.text((int(537*k),y+int(13*k)),'10 × 10 см',font=_F.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(27*k)),fill=15,anchor='mm'); im.save(P(76))

# --- 68: долният ред е отрязан още в ръкописа - чертае се наново
from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
SB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
im=_I.new('L',(1624,1000),255); d=_D.Draw(im)
for r in range(3):
    for c in range(4):
        x,y=c*424+4,r*344+4; b=(r+c)%2; d.rectangle([x,y,x+340,y+296],fill=204 if b else 235,outline=30,width=7); d.text((x+170,y+148),'Б' if b else 'А',font=_F.truetype(SB,64),fill=15,anchor='mm')
im.save(P(68))
# --- 75: по-едри мерки
LF='/home/claude/kn/LF.ttf'
im=_I.open(P(74)).convert('L'); W,H=im.size; k=W/600; f=_F.truetype(LF,int(46*k)); c=_I.new('L',(W+int(66*k),H+int(24*k)),255); c.paste(im,(0,0)); d=_D.Draw(c)
d.rectangle([int(496*k),int(225*k),W,int(275*k)],fill=255); d.text((int(570*k),int(250*k)),'10 см',font=f,fill=0,anchor='mm')
d.rectangle([int(170*k),int(505*k),int(320*k),H],fill=255); d.text((int(247*k),int(524*k)),'10 см',font=f,fill=0,anchor='mm'); c.save(P(74))
# --- 90: без празната рамка, по-едри надписи
im=_I.open(P(89)).convert('L'); k=im.size[0]/596; c=_I.new('L',(int(545*k),int(384*k)),255); ox,oy=60,8; c.paste(im.crop((int(ox*k),int(oy*k),int(545*k),int(386*k))),(0,0)); d=_D.Draw(c)
def R(x,y,X,Y): d.rectangle([int((x-ox)*k),int((y-oy)*k),int((X-ox)*k),int((Y-oy)*k)],fill=255)
def T(x,y,t,s=28): d.multiline_text((int((x-ox)*k),int((y-oy)*k)),t,font=_F.truetype(LF,int(s*k)),fill=0,anchor='mm',align='center',spacing=2)
def B(x,y,X,Y): d.rounded_rectangle([int((x-ox)*k),int((y-oy)*k),int((X-ox)*k),int((Y-oy)*k)],radius=int(8*k),fill=255,outline=0,width=int(1.6*k))
R(60,160,160,190); T(114,176,'≈ 18 см'); R(245,346,330,378); T(282,362,'≈ 9 см')
R(404,0,605,75); R(404,145,605,222); B(403,9,603,66); T(503,35,'Отвор отгоре',28); B(403,144,603,218); T(503,177,'Мека плоска\nформа',28); c.save(P(89))
# --- 10, кадър 1: куката беше вкарана наобратно; 27, кадър 3: 4 бримки вместо 5; 39: следи от отрязан надпис
def white(p):
    a=np.array(_I.open(p).convert('L')).astype(float); return _I.fromarray(np.clip((a-20)*255/(238-20),0,255).astype('uint8'))
im=_I.open(P(10)).convert('L'); d=_D.Draw(im); n=white('gen/fig10_p1.png'); k=n.size[0]/950
n=n.crop((0,int(118*k),n.size[0],int(604*k))); n=n.resize((690,int(690*n.size[1]/n.size[0])),_I.LANCZOS)
d.rectangle([13,153,700,452],fill=255); d.rectangle([24,440,690,473],fill=255); d.rectangle([462,72,700,200],fill=255)
Y=474-n.size[1]; base=im.crop((13,Y,13+690,474)); im.paste(_I.fromarray(np.minimum(np.array(base),np.array(n))),(13,Y))
y=Y+int((345-118)*690/950)+20; x0,x1=318,548
d.line([x0,y,x1,y],fill=0,width=3)
for x,s in((x0,1),(x1,-1)): d.line([x,y-16,x,y+16],fill=0,width=3); d.polygon([(x,y),(x+s*17,y-7),(x+s*17,y+7)],fill=0)
d.text(((x0+x1)//2,y+34),'най-малко 15 см',font=_F.truetype('IF.ttf',29),fill=0,anchor='mm')
im.save(P(10))
im=_I.open(P(27)).convert('L'); d=_D.Draw(im); n=white('gen/fig27_p3.png'); k=n.size[0]/950; bx=(1392,182,2028,510)
n=n.crop((0,int(108*k),n.size[0],int((108+950*(bx[3]-bx[1])/(bx[2]-bx[0]))*k))).resize((bx[2]-bx[0],bx[3]-bx[1]),_I.LANCZOS)
d.rectangle([bx[0],bx[1],bx[2],bx[3]],fill=255); d.rectangle([bx[0],130,1435,bx[1]],fill=255); im.paste(n,bx[:2]); im.save(P(27))
im=_I.open(P(39)).convert('L'); W,H=im.size; _D.Draw(im).rectangle([45,H-23,405,H-14],fill=255); im.save(P(39))
