import build as b,json,sys,subprocess
R=json.load(open('best.json'))
# usage: peek.py unit '{"s":..}' 
k=sys.argv[1]; P=json.loads(sys.argv[2])
P={**{'s':.8,'ld':1.22,'pm':.3,'fm':.3,'sc':{},'mv':{}},**P}
print([round(x,2) for x in b.measure(b.UD[k],P)])
b.HTML(string=b.doc(b.uhtml(b.UD[k],P)),base_url='out/').write_pdf('/tmp/pk.pdf')
subprocess.run('rm -f /tmp/pk-*.png; pdftoppm -r 60 -png /tmp/pk.pdf /tmp/pk; montage /tmp/pk-*.png -tile x1 -geometry +4+4 -background black /tmp/pk_%s.png'%k,shell=True)
for x in b.UD[k]['b']:
    if x['t']=='img':
        n=int(x['name'][5:]); w,h=b.isz(n); mn=b.MINW.get(str(n),0); print(n,w,h,'min',mn,'h@min',round(h/w*mn))
