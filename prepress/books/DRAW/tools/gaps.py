import fitz, sys
d = fitz.open(sys.argv[1]); MM = 72/25.4
res = []
for p in d:
    ys = [b[3] for b in p.get_text('blocks') if b[4].strip() and not b[4].strip().isdigit()]
    ys += [r['bbox'][3] for r in p.get_image_info()]
    bot = max(ys) if ys else 0
    free = (215 - 19)*MM - bot   # до долното поле (с bleed 5 мм)
    res.append((p.number+1, round(free/MM)))
big = [r for r in res if r[1] > 25 and r[0] > 4]
print(len(d), 'празно >25 мм:', big)
