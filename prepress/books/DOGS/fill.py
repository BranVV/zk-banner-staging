import glob,sys,subprocess,numpy as np,os,shutil
from PIL import Image
f=sys.argv[1]; shutil.rmtree('fill',True); os.makedirs('fill')
subprocess.run(['pdftoppm','-r','20','-gray',f,'fill/p'])
r=[]
for g in sorted(glob.glob('fill/p-*.pgm')):
    a=np.array(Image.open(g)); h=a.shape[0]; body=a[int(h*.06):int(h*.90)]
    rows=np.where(body.min(axis=1)<200)[0]; r.append((rows.max()+1)/body.shape[0] if len(rows) else 0)
print(' '.join(f'{i}:{x:.2f}' for i,x in enumerate(r,1) if x<0.7))
