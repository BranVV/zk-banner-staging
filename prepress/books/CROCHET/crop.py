import subprocess,os,re,sys,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
from caps import CAP
os.makedirs('out/crop',exist_ok=True)
BOTTOM={1,2,4,8,9,10,11,17}
MAN=eval(open('man.txt').read()) if os.path.exists('man.txt') else {}
def tsv(f):
    o=subprocess.run(['tesseract',f,'-','-l','rus','--psm','11','tsv'],capture_output=True,text=True,env=dict(os.environ,OMP_THREAD_LIMIT='1')).stdout
    return [(int(c[6]),int(c[7]),int(c[8]),int(c[9]),c[11]) for c in (r.split('\t') for r in o.split('\n')[1:]) if len(c)==12 and c[11].strip()]
def trim(a,p=6):
    d=a<225; ys=np.where(d.sum(1)>1)[0]; xs=np.where(d.sum(0)>1)[0]
    return a[max(0,ys[0]-p):ys[-1]+p,max(0,xs[0]-p):xs[-1]+p]
def do(n):
    f=f'out/img/image{n}.png'; a=np.array(Image.open(f)); H,W=a.shape; a=np.where(a>246,255,a).astype('uint8'); info=''
    if n in CAP:
        if n in MAN: t,b=MAN[n]; t=int(t*H); b=int(b*H)
        else:
            w=[x for x in tsv(f) if re.match(r'[ФOФо0].{0,2}[гтrГ]',x[4]) and x[3]>12]
            t,b=0,H
            if n in BOTTOM:
                c=[x for x in w if x[1]>H*.5]
                if c: b=min(x[1] for x in c)-10
                else: info='NOOCR'
            else:
                c=[x for x in w if x[1]<H*.35]
                if not c: info='NOOCR'
                else:
                    x=min(c,key=lambda x:x[1]); h=x[3]; y=x[1]+h
                    dark=(a<140)
                    # още редове на заглавието: до следващия хоризонтален ръб или празнина > .9h
                    mid=dark[:,int(W*.12):int(W*.88)]
                    r=y; gap=0
                    while r<H*.45:
                        s=mid[r].mean()
                        if s>.45: # ръб на лентата
                            while mid[r].mean()>.3: r+=1
                            break
                        gap=gap+1 if mid[r].sum()==0 else 0
                        if gap>h*.75:
                            # има ли ръб малко по-надолу
                            for q in range(r,min(H-1,r+int(h*.9))):
                                if mid[q].mean()>.45:
                                    r=q
                                    while mid[r].mean()>.3: r+=1
                                    break
                            break
                        r+=1
                    t=r+2
        a=a[t:b]
        d=a<140
        # рамка с отрязан горен край -> чертае се права линия
        top=d[4:24]; L=np.where(top.mean(0)>.9)[0]
        if len(L) and L[0]<W*.05 and L[-1]>W*.95: a[0:5,L[0]:L[-1]+1]=0; info+=' FRAME'
        bt=d[-24:-4]; L=np.where(bt.mean(0)>.9)[0]
        if len(L) and L[0]<W*.05 and L[-1]>W*.95 and d[-14:,int(W*.1):int(W*.9)].mean(1).max()<.5: a[-5:,L[0]:L[-1]+1]=0; info+=' BFRAME'
    a=trim(a); Image.fromarray(a).save(f'out/crop/image{n}.png'); return n,a.shape,info
ns=[int(x) for x in sys.argv[1:]] or range(1,136)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(do,ns):
        if r[2]: print(r)
