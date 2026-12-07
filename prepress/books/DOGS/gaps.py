import json,subprocess,re
rep=json.load(open('out/layoutfit.json'));st=[]
for p in range(1,len(rep)+1):
    t=subprocess.run(['pdftotext','-f',str(p),'-l',str(p),'out/vfit.pdf','-'],capture_output=True,text=True).stdout
    if re.match(r'(ГЛАВА\d|ПРИЛОЖЕНИЯ|ВЪВЕДЕНИЕ)',re.sub(r'\s','',t)[:20]): st.append(p)
L=['Във']+[f'Г{i}' for i in range(1,15)]+['Прил']
ends=[s-1 for s in st[1:]]+[len(rep)-3]
print(len(rep),st)
print({l:round(rep[e-1]['gap']*184) for l,e in zip(L,ends)})
print('mid>0.2',[(p,round(rep[p-1]['gap']*184)) for p in range(1,len(rep)-2) if p not in ends and rep[p-1]['gap']>0.2])
