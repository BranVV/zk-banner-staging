"""OCR (rus) на картинка -> редове с bbox. python3 ocr.py N  -> out/ocr/i-NNN.json + печат"""
import sys, json, csv, subprocess, io, os
from PIL import Image
n = int(sys.argv[1]); psm = sys.argv[2] if len(sys.argv) > 2 else '11'
src = f'/home/claude/dumite/img_bg/i-{n:03d}.png'
im = Image.open(src).convert('L')
S = 2
big = im.resize((im.width * S, im.height * S), Image.LANCZOS)
big.save('/tmp/ocr_in.png')
tsv = subprocess.run(['tesseract', '/tmp/ocr_in.png', '-', '-l', 'rus+eng', '--psm', psm, 'tsv'], capture_output=True, text=True).stdout
rows = list(csv.DictReader(io.StringIO(tsv), delimiter='\t', quoting=csv.QUOTE_NONE))
lines = {}
for r in rows:
    if r['level'] != '5' or not r['text'].strip(): continue
    if float(r['conf']) < 20: continue
    key = (r['block_num'], r['par_num'], r['line_num'])
    x, y, w, h = (int(r[k]) // S for k in ('left', 'top', 'width', 'height'))
    L = lines.setdefault(key, {'words': [], 'box': [x, y, x + w, y + h]})
    L['words'].append(r['text'])
    b = L['box']; L['box'] = [min(b[0], x), min(b[1], y), max(b[2], x + w), max(b[3], y + h)]
out = [{'t': ' '.join(L['words']), 'box': L['box']} for L in lines.values()]
out.sort(key=lambda l: (l['box'][1] // 8, l['box'][0]))
os.makedirs('/home/claude/dumite/out/ocr', exist_ok=True)
json.dump(out, open(f'/home/claude/dumite/out/ocr/i-{n:03d}.json', 'w'), ensure_ascii=False, indent=0)
for i, l in enumerate(out):
    print(i, l['box'], l['t'])
