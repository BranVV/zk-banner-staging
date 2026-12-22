import sys,json
from opt import *
import itertools
def g(a):
    k,n=a;u=b.UD[k];F=figs(u);rnd=random.Random(5);best=None
    for s in (.86,.8,.74,.68):
      for ld,pm,fm in ((1.27,.45,.5),(1.24,.35,.4),(1.22,.3,.3)):
        for t in range(3):
            P={'s':s,'ld':ld,'pm':pm,'fm':fm,'sc':{},'mv':{} if t==0 else {f:rnd.choice([-1,1]) for f in F if rnd.random()<(.5 if len(F)<5 else .2)}}
            r=b.measure(u,P);
            c=(max(0,len(r)-n)*10+(r[-1] if len(r)>n else 0),cost(r,P,n))
            if not best or c<best[0]: best=(c,r,P)
        if best[0][0]==0 and best[0][1]<25: return k,n,best
    return k,n,best
if __name__=='__main__':
    R=json.load(open('best.json'))
    with ProcessPoolExecutor(2) as ex:
        for k,n,(c,r,P) in ex.map(g,[('p17',5)]):
            print(k,n,c,[round(x,2) for x in r],P,flush=True)
            if c[0]==0: R[f'{k}:{n}']=dict(c=c[1],r=r,P=P); json.dump(R,open('best.json','w'))
