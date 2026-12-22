import sys,json,random,time
import build as b
from concurrent.futures import ProcessPoolExecutor
def figs(u):
    us=[u]+(b.UT if u['id']=='ch4' else [])
    return [str(int(x['name'][5:])) for v in us for x in v['b'] if x['t']=='img']
def cost(r,P,n):
    c=1000*abs(len(r)-n)+(300*r[-1] if len(r)>n else 0)
    for x in r[:-1]: c+=220*max(0,.94-x)**2+(60 if x<.62 else 0)
    c+= 900*max(0,.56-r[-1]) if len(r)<=n else 0
    c+=sum(abs(v)*.7 for v in P['mv'].values())+sum(30*(1-v)**2 for v in P['sc'].values())
    c+=60*max(0,1-P['s'])**2*3+12*max(0,P['s']-1)+90*abs(P['ld']-1.29)+6*max(0,P['pm']-.5)+6*max(0,.5-P['pm'])*3
    return c
def run(a):
    k,n,N,seed=a; u=b.UD[k]; rnd=random.Random(seed); F=figs(u)
    best=None; cache={}
    def ev(P):
        q=json.dumps(P,sort_keys=True)
        if q not in cache:
            r=b.measure(u,P); import re
            h=[int(x) for x in re.findall(r'Фиг\. (\d+)\.',b.uhtml(u,P))]
            cache[q]=(cost(r,P,n)+80*sum(x>y for x,y in zip(h,h[1:]))+12*sum(abs(v)>1 for v in P['mv'].values()),r)
        return cache[q]
    base=[]
    for s in (1.15,1.05,.98,.9,.82,.76):
        for ld,pm in ((1.33,.65),(1.29,.5),(1.24,.4)):
            P={'s':s,'ld':ld,'pm':pm,'fm':.7,'sc':{},'mv':{}}; base.append((ev(P)[0],json.dumps(P)))
    base.sort(); cur=json.loads(base[0][1]); cc=base[0][0]; best=(cc,cur)
    for i in range(N):
        P=json.loads(json.dumps(cur)); m=rnd.random()
        if F and m<.4:
            f=rnd.choice(F); v=P['mv'].get(f,0)+rnd.choice([-1,1]); P['mv'][f]=max(-2,min(3,v)); 
            if P['mv'][f]==0: del P['mv'][f]
        elif F and m<.75: f=rnd.choice(F); P['sc'][f]=round(max(.78,min(1.3,P['sc'].get(f,1)+rnd.choice([-.12,-.06,.06,.12]))),2)
        elif m<.85: P['s']=round(max(.74,min(1.3,P['s']+rnd.choice([-.04,.04,-.08,.08]))),2)
        elif m<.93: P['ld']=round(max(1.22,min(1.4,P['ld']+rnd.choice([-.02,.02]))),2)
        elif m<.97: P['pm']=round(max(.3,min(.95,P['pm']+rnd.choice([-.05,.05,-.1]))),2)
        else: P['fm']=round(max(.4,min(1.4,P['fm']+rnd.choice([-.2,.2]))),2)
        c,_=ev(P)
        if c<=cc or rnd.random()<__import__('math').exp((cc-c)/2.5): cur,cc=P,c
        if cc<best[0]: best=(cc,cur)
        if best[0]<4: break
    cc,cur=best
    return k,n,cc,ev(cur)[1],cur
if __name__=='__main__':
    jobs=[]
    lim=int(sys.argv[1]); only=sys.argv[2:]
    for u in b.U:
        if u['k']=='part' or (only and u['id'] not in only): continue
        n0=len(b.measure(u,{'s':1,'ld':1.29,'pm':.5,'fm':.7,'sc':{},'mv':{}}))
        for n in {n0,n0-1}: 
            if n>0: jobs.append((u['id'],n,lim,1))
    t=time.time(); R={}
    with ProcessPoolExecutor(2) as ex:
        for k,n,c,r,P in ex.map(run,jobs):
            R.setdefault(k,{})[n]=dict(c=round(c,1),r=[round(x,2) for x in r],P=P); print(k,n,round(c,1),' '.join(f'{x:.2f}' for x in r),flush=True)
    json.dump(R,open('opt.json','w')); print('t',time.time()-t)
