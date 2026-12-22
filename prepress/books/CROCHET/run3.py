import json,sys,os
from opt import *
T=dict(intro=1,ch1=5,ch2=3,ch3=5,ch4=19,ch5=5,ch6=5,ch7=5,ch8=4,ch9=4,ch10=1,p1=2,p2=2,p3=3,p4=3,p5=3,p6=2,p7=2,p8=3,p9=2,p10=2,p11=3,p12=3,p13=3,p14=3,p15=3,p16=5,p17=5,p18=3,p19=4,p20=3,ch11=8,ch12=7,ch13=8,ch14=5,ch15=6,end=1)
json.dump(T,open('T.json','w'))
assert sum(T.values())+5==156,sum(T.values())
only=sys.argv[2:]
R=json.load(open('best.json')) if os.path.exists('best.json') else {}
J=[(k,n,int(sys.argv[1]),s) for k,n in T.items() if (not only or k in only) and k!='ch4' for s in ((1,2) if only else (1,))]
if not only or 'ch4' in only: J=[('ch4',19,60,1)]+J
with ProcessPoolExecutor(2) as ex:
    for k,n,c,r,P in ex.map(run,J):
        q=k+':'+str(n)
        if q not in R or c<R[q]['c']: R[q]=dict(c=c,r=r,P=P)
        print(k,n,round(c,1),' '.join(f'{x:.2f}' for x in r),{a:P[a] for a in('s','ld','pm','fm')},flush=True)
        json.dump(R,open('best.json','w'))
print('DONE')
