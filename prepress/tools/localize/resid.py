import sys,glob,os,re
from multiprocessing import Pool
from ocrlines import ocr
def job(f):
    rows=ocr(f)
    w=[r['text'] for r in rows if re.search('[А-Яа-я]{3,}',r['text']) and r['conf']>70]
    return os.path.basename(f),w
if __name__=='__main__':
    with Pool(2) as p:
        for f,w in p.map(job,sorted(glob.glob(sys.argv[1]+'/*.png'))):
            if w: print(f,w)
