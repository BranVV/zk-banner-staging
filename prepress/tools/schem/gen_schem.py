import sys
from PIL import Image
from schem import draw3d, place_callouts, front_view
from projects_schem import build, IMG
SRC = {'bg': 'chk/bak_bg', 'rs': 'chk/bak2_rs', 'ro': 'chk/bak2_ro'}
DST = {'bg': 'out/img2', 'rs': 'out/img2_rs', 'ro': 'out/img2_ro'}
MM = {'bg': 'мм', 'rs': 'mm', 'ro': 'mm'}
A3 = (100, 150, 790, 645)
pids = [int(x) for x in sys.argv[2:]] or sorted(IMG)
langs = sys.argv[1].split(',')
for L in langs:
    for pid in pids:
        P, FV, W, H, pref = build(pid)
        base = 'image64' if pid == 25 else IMG[pid]
        im = Image.open(f'{SRC[L]}/{base}.png').convert('L')
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        d.rectangle([30, 110, 820, 668], fill=251)
        d.rectangle([852, 205, 1402, 612], fill=247)
        s, ox, oy, idb = draw3d(im, P, A3)
        miss = place_callouts(im, P, idb, A3, prefer=pref)
        front_view(im, FV, (890, 245, 1235, 565), W, H, MM[L])
        if pid == 25:
            from PIL import ImageFont
            import numpy as np
            a = np.array(im)
            m = (a[628:660, 880:1400] < 150).any(0); xs = np.where(m)[0] + 880
            gap = [xs[i] for i in range(len(xs) - 1) if xs[i + 1] - xs[i] > 25][0]
            d.rectangle([885, 626, gap + 6, 662], fill=247)
            dep = {'bg': 'Дълб.: 420 мм', 'rs': 'Dub.: 420 mm', 'ro': 'Adânc.: 420 mm'}[L]
            d.text((xs[0], 651), dep, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20), fill=56, anchor='ls')
            d.rectangle([40, 674, 800, 714], fill=251)
            foot = {'bg': 'ПРОЕКТ 25 • СХЕМА БЕЗ МАЩАБ', 'rs': 'PROJEKAT 25 • ŠEMA BEZ RAZMERE', 'ro': 'PROIECT 25 • SCHIȚĂ FĂRĂ SCARĂ'}[L]
            d.text((49, 701), foot, font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 21), fill=119, anchor='ls')
        im.save(f'{DST[L]}/{IMG[pid]}.png')
        print(L, pid, IMG[pid], 'скрити номера:', miss)
