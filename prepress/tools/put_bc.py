"""Слага векторен баркод (PDF) на задната корица. python3 put_bc.py COVER.pdf BARCODE.pdf OUT.pdf X_mm Y_mm (горен ляв ъгъл)"""
import sys, fitz
MM = 72/25.4
c = fitz.open(sys.argv[1]); b = fitz.open(sys.argv[2]); x, y = float(sys.argv[4]), float(sys.argv[5])
r = b[0].rect; p = c[0]
p.show_pdf_page(fitz.Rect(x*MM, y*MM, x*MM + r.width, y*MM + r.height), b, 0)
c.save(sys.argv[3], deflate=True, garbage=3)
