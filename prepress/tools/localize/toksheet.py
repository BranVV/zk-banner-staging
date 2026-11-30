import json
from PIL import Image, ImageDraw
R = json.load(open('chk/tok.json'))
for L in ('rs', 'ro'):
    rows = []
    for f, b in R:
        im = Image.open(f.replace('imgsrc', f'out/img2_{L}')).convert('L')
        b = (b[0], b[1], min(im.size[0], b[2]), min(im.size[1], b[3]))
        c = im.crop(b)
        if c.size[0] > 1000: c = c.resize((1000, int(c.size[1] * 1000 / c.size[0])))
        rows.append((f.split('/')[-1][5:-4], c))
    n = 0
    for i in range(0, len(rows), 28):
        chunk = rows[i:i + 28]
        H = sum(c.size[1] + 6 for _, c in chunk)
        sh = Image.new('L', (1060, H), 255); d = ImageDraw.Draw(sh); y = 0
        for lab, c in chunk:
            d.text((2, y + 4), lab, fill=0); sh.paste(c, (60, y)); y += c.size[1] + 6
            d.line([(0, y - 3), (1060, y - 3)], fill=200)
        sh.save(f'chk/tok_{L}_{n}.png'); n += 1
    print(L, n)
