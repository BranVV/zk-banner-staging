rm -rf cs; mkdir cs; pdftoppm -r 62 -gray -png "$1" cs/p
python3 - <<'P'
from PIL import Image, ImageDraw;import glob
fs=sorted(glob.glob('cs/p-*.png'))
for s in range(0,len(fs),18):
  ims=[Image.open(f) for f in fs[s:s+18]];w,h=ims[0].size
  sh=Image.new('L',(w*6,h*3),255);d=ImageDraw.Draw(sh)
  for i,im in enumerate(ims):
    x,y=(i%6)*w,(i//6)*h; sh.paste(im,(x,y)); d.rectangle([x,y,x+w-1,y+h-1],outline=0); d.text((x+4,y+2),str(s+i+1),fill=0)
  sh.save(f'cs/sheet{s//18}.png')
P
