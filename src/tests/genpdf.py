# тестовые PDF для t65–t67, t74: txt_test.pdf (текст, повёрнутый текст), txt_uk.pdf («иероглифы» cp1251), many.pdf (5 листов)
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
W,H=landscape(A3)
c=canvas.Canvas('blk/txt_test.pdf',pagesize=(W,H));c.setFont('DV',14)
c.rect(20,20,W-40,H-40)
c.drawString(100,505,'Технические требования');c.drawString(100,480,'1. Размеры для справок.');c.drawString(100,465,'2. Острые кромки притупить.')
c.saveState();c.translate(595,350);c.rotate(90);c.drawString(-60,0,'Повёрнутый текст');c.restoreState()
c.drawString(110,296,'Плита основания');c.drawString(110,270,'Ø20 2×45° ±0,1');c.showPage();c.save()
c=canvas.Canvas('blk/many.pdf',pagesize=A4)
for i in range(5):
  c.setFont('DV',24);c.rect(20,20,555,800);c.drawString(60,780,f'Лист {i+1} из 5');c.circle(300,400,40+i*25);c.showPage()
c.save()
# «иероглифы»: кириллица записана байтами cp1251 стандартным шрифтом Helvetica (WinAnsi, без ToUnicode) — как в старых PDF
lines=[('1. *Розміри для довідок.','cp1251',700),('2. Гострі крайки притупити.','cp1251',680),('3. Їх шліфувати, ґрунт та є','cp1251',660),('Плита основи','cp1251',600),('Ø20 2×45° ±0,1 Ra 12,5','cp1252',560)]
def esc(b):return b.replace(b'\\',b'\\\\').replace(b'(',b'\\(').replace(b')',b'\\)')
cs=b''.join(b'BT /F1 14 Tf 72 %d Td (%s) Tj ET\n'%(y,esc(t.encode(e))) for t,e,y in lines)
objs=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
 b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>',
 b'<< /Length %d >>\nstream\n'%len(cs)+cs+b'endstream',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>']
out=b'%PDF-1.4\n';offs=[]
for i,o in enumerate(objs):offs.append(len(out));out+=b'%d 0 obj\n'%(i+1)+o+b'\nendobj\n'
x=len(out);out+=b'xref\n0 %d\n0000000000 65535 f \n'%(len(objs)+1)+b''.join(b'%010d 00000 n \n'%o for o in offs)
out+=b'trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n'%(len(objs)+1,x)
open('blk/txt_uk.pdf','wb').write(out)
print('ok')
