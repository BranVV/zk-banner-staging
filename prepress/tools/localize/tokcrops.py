import json, os
from multiprocessing import Pool
from PIL import Image
from ocrlines import ocr, lines
from imgtr import norm
LOG = json.load(open('out/img2_rs/_log.json'))
def job(f):
    tok = {t for t, r in LOG[f]['done'] if r == 'tokens'}
    if not tok: return []
    out = []
    for l in lines(ocr(f)):
        if l['text'] in tok:
            x0, y0, x1, y1 = [int(v) for v in l['box']]
            out.append((f, (max(0, x0 - 40), max(0, y0 - 10), x1 + 160, y1 + 10)))
    return out
with Pool(8) as p: R = sum(p.map(job, sorted(LOG)), [])
json.dump(R, open('chk/tok.json', 'w'))
print(len(R))
