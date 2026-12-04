#!/bin/bash
# sheets.sh PDF -> cs/sheetN.png (по 24 стр.)
rm -rf cs; mkdir -p cs; pdftoppm -r 40 -png "$1" cs/p
python3 - <<'P'
from PIL import Image, ImageDraw;import glob
fs=sorted(glob.glob('cs/p-*.png'))
for s in range(0,len(fs),24):
  ims=[Image.open(f) for f in fs[s:s+24]];w,h=ims[0].size
  sh=Image.new('RGB',(w*8,h*3),'white');d=ImageDraw.Draw(sh)
  for i,im in enumerate(ims):
    x,y=(i%8)*w,(i//8)*h; sh.paste(im,(x,y)); d.rectangle([x,y,x+w-1,y+h-1],outline=(200,0,0)); d.text((x+4,y+2),str(s+i+1),fill=(255,0,0))
  sh.save(f'cs/sheet{s//24}.png')
P
