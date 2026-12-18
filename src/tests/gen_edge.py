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
