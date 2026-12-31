# данные для t94: деталь разной высоты (прорезь посередине) и зеркальная пара
import os
def dxf(path,polys,circles=()):
  s='0\nSECTION\n2\nENTITIES\n'
  for P in polys:
    s+='0\nLWPOLYLINE\n8\n0\n90\n%d\n70\n1\n'%len(P)
    for v in P: s+='10\n%s\n20\n%s\n'%(v[0],v[1])+('42\n%s\n'%v[2] if len(v)>2 else '')
  for x,y,r in circles: s+='0\nCIRCLE\n8\n0\n10\n%s\n20\n%s\n40\n%s\n'%(x,y,r)
  s+='0\nENDSEC\n0\nEOF\n'; os.makedirs(os.path.dirname(path),exist_ok=True); open(path,'w').write(s)
def slot(T):
  W=1350;cy=T/2;outer=[(0,0),(W,0),(W,T-40),(W-20,T),(20,T),(0,T-40)]
  ring=lambda r:[(350,cy-r),(1000,cy-r,1),(1000,cy+r),(350,cy+r,1)]
  return [outer,ring(150),ring(110)],[(25,T-60,3),(25,T-75,3),(W-25,T-60,3),(W-25,T-75,3)]
for d,T in (('A',724),('B',570)): p,c=slot(T); dxf('edge/%s/АЮИА.900-01.00.00.01-St-1.dxf'%d,p,c)
def plate(m):
  f=lambda x:1400-x if m else x
  return [[(f(x),y) for x,y in [(0,0),(1400,0),(1400,200),(0,200)]],[(f(x),y) for x,y in [(60,120),(100,120),(100,130),(60,130)]]],[(100,40,5),(700,40,5),(1300,40,5),(f(200),160,4)]
for d,m in (('A',0),('B',1)): p,c=plate(m); dxf('edge/%s/АЮИА.900-01.00.00.02-St-1.dxf'%d,p,c)
# пары по контуру (t97): номера у старых файлов другие или их нет
def rect(w,h,holes): return [[(0,0),(w,0),(w,h),(0,h)]],holes
p,c=rect(500,300,[(50,50,5),(450,50,5),(250,250,8)]); dxf('geo/A/АЮИА.500-01.00.00.01-St-2.dxf',p,c); dxf('geo/B/Кронштейн старый.dxf',[[(float(x),float(y)) for x,y in P] for P in p],[(float(x),float(y),float(r)) for x,y,r in c])   # тот же контур, записан иначе (500.0 вместо 500)
p,c=rect(800,120,[(40,60,6),(760,60,6)]); dxf('geo/A/АЮИА.500-01.00.00.02-St-3.dxf',p,c)
p,c=rect(800,120,[(40,60,6),(760,60,6),(400,60,10)]); dxf('geo/B/АЮИА.311-07.00.00.09-St-3.dxf',p,c)   # близкая: лишнее отверстие
p,c=rect(1200,90,[(30,45,4)]); dxf('geo/A/АЮИА.500-01.00.00.03-St-2.dxf',p,c)   # пары нет
p,c=rect(300,300,[(150,150,40)]); dxf('geo/B/Фланец.dxf',p,c)   # другая деталь — без пары
