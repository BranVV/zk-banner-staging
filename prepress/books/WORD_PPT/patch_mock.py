import numpy as np
from PIL import Image, ImageDraw, ImageFont
im=Image.open('cover_cmyk_orig.tif'); a=np.array(im).astype(float)
OX,OY=2180,1880
regs=[((52,38,158,64),'Uvod'),((52,150,182,180),'Glavni delovi'),((52,288,166,316),'Zaključak')]
for (x0,y0,x1,y1),w in regs:
    X0,Y0,X1,Y1=OX+x0,OY+y0,OX+x1,OY+y1
    for y in range(Y0,Y1):
        L=a[y,X0-4:X0-1].mean(axis=0); R=a[y,X1+1:X1+4].mean(axis=0)
        t=np.linspace(0,1,X1-X0)[:,None]; a[y,X0:X1]=L*(1-t)+R*t
im2=Image.fromarray(a.clip(0,255).astype('uint8'),'CMYK')
f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf',18)
f.set_variation_by_axes([620,100])
c=(230,192,112,105)
for (x0,y0,x1,y1),w in regs:
    layer=Image.new('L',(260,40),0); ImageDraw.Draw(layer).text((2,4),w,font=f,fill=255)
    layer=layer.rotate(1.0,resample=Image.BICUBIC)
    im2.paste(Image.new('CMYK',layer.size,c),(OX+x0+3,OY+y0+1),layer)
im2.save('cover_cmyk_rs.tif',compression='tiff_lzw')
im2.crop((OX,OY,OX+520,OY+350)).convert('RGB').save('mock_rs.png')
