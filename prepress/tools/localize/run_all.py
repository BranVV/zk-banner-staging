import sys, json, glob, os
from multiprocessing import Pool
from imgtr import translate_image
lang = sys.argv[1]; src = sys.argv[2]; dst = sys.argv[3]
os.makedirs(dst, exist_ok=True)
files = sorted(glob.glob(src + '/*.png'))
def job(f):
    log = {}
    translate_image(f, os.path.join(dst, os.path.basename(f)), lang, log)
    return log
if __name__ == '__main__':
    with Pool(8) as p: logs = p.map(job, files)
    L = {}
    for l in logs: L.update(l)
    json.dump(L, open(dst + '/_log.json', 'w'), ensure_ascii=False, indent=1)
    for f, v in L.items():
        for m in v['miss']: print(os.path.basename(f), 'MISS', m)
