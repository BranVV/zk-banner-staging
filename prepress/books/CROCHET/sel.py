import json
R=json.load(open('best.json')); T=json.load(open('T.json'))
c={'gl':14,'pt':9.3,'ld':1.29,'sc':.86,'u':{}}
M=json.load(open('manual.json')) if __import__('os').path.exists('manual.json') else {}
for k,n in T.items():
    k2=f'{k}:{n}'
    c['u'][k]=M.get(k) or (R[k2]['P'] if k2 in R else {'s':1.2,'ld':1.33,'pm':.6,'fm':.9,'sc':{},'mv':{}})
json.dump(c,open('cfg.json','w'),ensure_ascii=False,indent=1)
