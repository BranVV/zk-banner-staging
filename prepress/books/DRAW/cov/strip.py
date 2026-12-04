"""Корица: маха векторния текст и баркода - пътищата, запълнени с тъмния цвят на текста, с черно или с бяло (баркод);
остават фонът, картините и златните рамки (сенчене, изрязано с пътища)."""
import pikepdf
pdf = pikepdf.open('cover_bg.pdf'); pg = pdf.pages[0]
ops = pikepdf.parse_content_stream(pg)
CONS = {'m', 'l', 'c', 'v', 'y', 'h', 're'}
PAINT = {'f', 'f*', 'F', 'B', 'B*', 'b', 'b*', 'S', 's'}
out = []; buf = []; col = None; dropped = 0; first_fill = True; kinds = {}
for operands, op in ops:
    o = str(op)
    if o in ('k', 'rg', 'g', 'sc', 'scn'):
        col = tuple(round(float(x), 3) for x in operands if not isinstance(x, pikepdf.Name)); out.append((operands, op)); continue
    if o in CONS: buf.append((operands, op)); continue
    if o in PAINT:
        kinds[col] = kinds.get(col, 0) + 1
        if first_fill: first_fill = False; out += buf + [(operands, op)]; buf = []; continue
        dark = col is not None and (len(col) == 4 and (col[3] > 0.5 or (col[0] > .6 and col[1] > .6)) or (len(col) == 4 and sum(col) == 0))
        if dark: dropped += 1; buf = []; continue
        out += buf + [(operands, op)]; buf = []; continue
    out += buf; buf = []; out.append((operands, op))
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
pdf.save('cov/cover_clean.pdf'); print('махнати', dropped, kinds)
