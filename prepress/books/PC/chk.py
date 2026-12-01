import sys,subprocess,re
f=sys.argv[1]; n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',f],capture_output=True,text=True).stdout).group(1))
imgs=set(int(l.split()[0]) for l in subprocess.run(['pdfimages','-list',f],capture_output=True,text=True).stdout.split('\n')[2:] if l.split())
orph=[]
for i in range(1,n+1):
    t=subprocess.run(['pdftotext','-f',str(i),'-l',str(i),'-layout',f,'-'],capture_output=True,text=True).stdout
    L=[l for l in t.split('\n') if l.strip() and not re.fullmatch(r'\s*\d{1,3}\s*',l)]
    if 0<len(L)<=3 and i not in imgs and not re.search(r'Ч\s*А\s*С\s*Т|С\s*П\s*Р\s*А',t): orph.append((i,L[0].strip()[:30]))
t159=subprocess.run(['pdftotext','-f','159','-l','159',f,'-'],capture_output=True,text=True).stdout[:20].strip()
print(f, n, 'orph', orph, '159:', t159)
