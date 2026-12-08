"""Стр. 162 RO: последна страница (изискване за RO) - заглавие, подзаглавие, „Prima ediție“, ISBN (празно до получаването му), град, права."""
from weasyprint import HTML
ISBN = ''   # RO ISBN за тази книга още няма
css = """@page{size:158mm 220mm;margin:0}body{margin:0}
.pg{width:158mm;height:220mm;text-align:center;padding-top:72mm;box-sizing:border-box;font:400 9.5pt/1.55 'Fira Sans'}
.t{font-weight:800;font-size:12pt}"""
h = f'''<!doctype html><html lang="ro"><head><meta charset="utf-8"><style>{css}</style></head><body><div class="pg">
<div class="t">DESENEAZĂ CU UȘURINȚĂ!</div><div>GHID PRACTIC DE DESEN</div><br><div>Prima ediție</div>
{f"<div>ISBN {ISBN}</div>" if ISBN else ""}<div>Golden Key Publishing Ltd.</div><div>Sofia, 2026</div><br>
<div>Toate drepturile rezervate © Golden Key Publishing Ltd., 2026</div></div></body></html>'''
open('out/last162ro.html', 'w').write(h); HTML('out/last162ro.html').write_pdf('out/last162ro.pdf'); print('ok')
