from PIL import Image
import json
a=Image.open('out/crop/image10.png').convert('L'); W,H=a.size
b=Image.open('out/crop/image27.png').convert('L')
D='/home/claude/zk-banner-staging/'; d=D+'source/CROCHET/prepress/'
a.crop((0,0,W//2-2,int(H*.505))).save(d+'fig10_p1.png'); w,h=b.size; b.crop((int(w*1352/2000),0,w,h)).save(d+'fig27_p3.png')
j=json.load(open(D+'jobs/CROCHET_BG_2026-12-23-prepress.json')); j['date']='2026-12-23-figs'; j['source_campaign']='Предпечат - Плетене на една кука (фиг. 10 и 27, поправка)'
j['defaults']['api_size']='1536x1024'
P10="""The input is panel 1 of a crochet instruction figure (black-and-white line drawing). Redraw ONLY the drawing, on a pure white background, in exactly the same clean line style, line thickness and stitch texture. Do NOT include the panel frame, the number badge, or any text, numbers or dimension lines.

WHAT TO DRAW: a crocheted fabric (rows of single crochet) occupies the lower LEFT part of the picture; its right edge is visible. At the top right corner stitch there is ONE working loop. A crochet hook is inside that loop. The hook comes in FROM THE RIGHT: its long shaft and handle extend to the UPPER RIGHT, and its small HOOKED TIP, clearly visible, points to the LEFT, just left of the loop. (In the input the hook is drawn the wrong way round, with the handle on the left and no hooked tip - fix this.)
There is only ONE yarn tail in the whole picture: the working yarn, which leaves the last stitch at the top right corner of the fabric, runs to the right BELOW the hook shaft in a gentle, almost horizontal wave, and ends at an open pair of small SCISSORS at the far right that is cutting it (two or three short cut marks). Remove the second loose strand that comes out of the lower edge of the fabric.
Leave empty white space under the yarn tail, right of the fabric (a dimension line is added later). Wide 3:2 picture, everything fully inside the picture. No colour, no text."""
P27="""The input is one panel of a crochet instruction figure. Redraw ONLY the drawing on a pure white background, in exactly the same realistic grayscale style: twisted light yarn, metal crochet hook, foundation chain. Do NOT include the panel frame, the number badge, or any text.

FIX THE COUNT (critical): there must be EXACTLY FOUR loops of yarn over the hook shaft - count them: 1, 2, 3, 4 - well separated and easy to count. In the input there are five, which is wrong. From right to left: loop 1 (the working loop, rising from the right end of the chain), loop 2 and loop 3 (two yarn-overs wrapped around the shaft, NOT connected to the chain), loop 4 (the loop just pulled up out of a chain stitch, both of its legs go down into that chain stitch). The hook lies almost horizontally, its hooked tip points to the LEFT, left of loop 4; the shaft leaves the picture at the right edge. The working yarn comes from the upper left to the hook. The foundation chain runs horizontally below. Wide picture. Full grayscale, no text, no numbers."""
j['banners']=[{'source':'source/CROCHET/prepress/fig10_p1.png','format':'FIG10','angle':f'p1-{k}','prompt':P10} for k in 'ab']+[{'source':'source/CROCHET/prepress/fig27_p3.png','format':'FIG27','angle':f'p3-{k}','prompt':P27} for k in 'ab']
json.dump(j,open(D+'jobs/CROCHET_BG_2026-12-23-figs.json','w'),ensure_ascii=False,indent=1)
