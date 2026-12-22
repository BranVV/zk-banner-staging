import subprocess,os,json,re,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
def f(n):
    p=f'out/crop/image{n}.png'; w,h=Image.open(p).size
    o=subprocess.run(['tesseract',p,'-','-l','rus','--psm','11','tsv'],capture_output=True,text=True,env=dict(os.environ,OMP_THREAD_LIMIT='1')).stdout
    H=[]
    for r in o.split('\n')[1:]:
        c=r.split('\t')
        if len(c)==12 and float(c[10])>55 and re.fullmatch(r'[А-Яа-я]{4,}[.,:;]?',c[11].strip()):
            t=c[11].strip(); asc=bool(re.search('[А-ЯбвйДЦЩцщруф]',t)); H.append(int(c[9])/(1 if asc else .74)*(.8 if re.search('[руфцщ]',t) and re.search('[А-Яб]',t) else 1))
    if len(H)<2: return n,0,w,h
    return n,float(np.percentile(H,20)),w,h
with ThreadPoolExecutor(2) as ex: R=list(ex.map(f,range(1,136)))
M={}
for n,t,w,h in R:
    if t: 
        m=1.5*w/t   # височина на главна буква поне ~1.5 мм (≈ 6 pt)
        if h/w*m>150: m=150*w/h
        M[str(n)]=round(min(121,m),1)
json.dump(M,open('minw.json','w')); print({k:v for k,v in M.items()})
