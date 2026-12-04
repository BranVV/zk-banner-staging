import fitz, sys
from PIL import Image
d = fitz.open(sys.argv[1]); pre = sys.argv[2]; s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
ims = [Image.frombytes('RGB', (p.width, p.height), p.samples) for p in (pg.get_pixmap(dpi=38) for pg in d)]
w, h = ims[0].size
for s in range(0, len(ims), 24):
    sh = Image.new('RGB', (w*6, h*4), 'white')
    for k, im in enumerate(ims[s:s+24]): sh.paste(im, ((k % 6)*w, (k//6)*h))
    sh.save(f'{pre}_{s//24:02d}.png')
print(len(ims))
