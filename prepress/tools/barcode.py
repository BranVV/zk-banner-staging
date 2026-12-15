"""EAN-13 ISBN баркод, вектор, само K, бяла подложка 42x27 мм, надпис „ISBN …“ отгоре."""
import sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.graphics.barcode import eanbc
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
K = CMYKColor(0, 0, 0, 1); W = CMYKColor(0, 0, 0, 0)
def make(isbn, out):
    digits = isbn.replace('-', '')
    W_, H_ = 42*mm, 27*mm
    c = canvas.Canvas(out, pagesize=(W_, H_)); c.setFont('DV', 7.5)
    c.setFillColor(W); c.rect(0, 0, W_, H_, stroke=0, fill=1)
    b = eanbc.Ean13BarcodeWidget(digits[:12], barHeight=17*mm, barWidth=0.33*mm, fontSize=8, fontName='DV',
                                 barFillColor=K, textColor=K, humanReadable=1)
    x0, y0, x1, y1 = b.getBounds(); d = Drawing(x1-x0, y1-y0); d.add(b)
    renderPDF.draw(d, c, (W_-(x1-x0))/2 - x0, 2*mm - y0)
    c.setFillColor(K); c.setFont('DV', 7.5); c.drawCentredString(W_/2, H_-4.2*mm, 'ISBN ' + isbn)
    c.save()
if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2])
