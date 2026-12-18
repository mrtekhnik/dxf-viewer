// сравнение DXF: зеркальные детали (по умолчанию разные, «mirSame»), совмещение по совпадающему краю у деталей разной ширины
const fs=require('fs');let c=fs.readFileSync('/home/claude/dxf-viewer/src/core.part','utf8');c=c.slice(c.indexOf("<script>\n'use strict';")+9);
eval(c+';global.DXFCORE=DXFCORE;');eval(fs.readFileSync('/home/claude/dxf-viewer/src/geom.part','utf8').split('const GEO=GEOCORE()')[0]+';global.GEO=GEOCORE();');
const Core=DXFCORE();const enc=new TextEncoder();
const dxf=(polys,circles)=>{let s='0\nSECTION\n2\nENTITIES\n';
  for(const P of polys){s+='0\nLWPOLYLINE\n8\n0\n90\n'+P.length+'\n70\n1\n';for(const [x,y,b] of P)s+='10\n'+x+'\n20\n'+y+'\n'+(b?'42\n'+b+'\n':'');}
  for(const [x,y,r] of circles)s+='0\nCIRCLE\n8\n0\n10\n'+x+'\n20\n'+y+'\n40\n'+r+'\n';
  s+='0\nENDSEC\n0\nEOF\n';const b=enc.encode(s);return Core.parseDXF(b.buffer,'x');};
const errs=[];
// 1) несимметричная пластина и её зеркало
const plate=m=>{const f=x=>m?1400-x:x;const P=[[0,0],[1400,0],[1400,200],[0,200]].map(([x,y])=>[f(x),y]);
  const slot=[[60,120],[100,120],[100,130],[60,130]].map(([x,y])=>[f(x),y]);const C=[[100,40,5],[700,40,5],[1300,40,5],[f(200),160,4]];return dxf([P,slot],C);};
const A=plate(false),B=plate(true);
let r=GEO.compare(A,B,0.01,null,false);console.log('зеркало, разные:',r.same,r.mirSame,r.mir);
if(r.same||!r.mirSame)errs.push('зеркало по умолчанию: '+[r.same,r.mirSame]);
r=GEO.compare(A,B,0.01,null,true);console.log('зеркало, одинаковые:',r.same,r.mir);
if(!r.same||!r.mir)errs.push('зеркало разрешено: '+[r.same,r.mir]);
r=GEO.compare(A,plate(false),0.01,null,false);if(!r.same||r.mirSame)errs.push('та же деталь: '+[r.same,r.mirSame]);
// 2) одинаковый верх, ниже на 1 мм (другая ширина): верх должен совпасть точно, отличие — только внизу
const part=h=>{const P=[[0,40],[30,40],[30,0+(h-609)*0],[0,0]];
  const W=1350,T=h;const outer=[[0,0],[W,0],[W,T-40],[W-20,T],[20,T],[0,T-40]];
  const C=[];for(let i=0;i<8;i++)C.push([100+i*160,T-25,4]);C.push([60,T-60,3],[W-60,T-60,3]);   // отверстия у верхнего края
  return dxf([outer,[[500,T-200],[850,T-200],[850,T-300],[500,T-300]]],C);};
const P1=part(609),P2=part(610);
r=GEO.compare(P1,P2,0.01,null,false);
const topOk=r.a.runs.every(q=>q.y.every(y=>y<r.A.bbox[3]-45));   // всё отличное — ниже верхних отверстий
console.log('разная ширина: мест',r.clusters.length,'совпало',r.a.frac.toFixed(2),r.b.frac.toFixed(2),'верх совпал',topOk);
if(!topOk||r.a.frac<0.5)errs.push('совмещение по краю: '+r.a.frac.toFixed(2));
// 2б) как на заводе: прорезь посередине (по ней «середина» совпадает), верх с отверстиями одинаковый, деталь выше на 1 мм —
//     совмещать по наружному контуру (верх), а не по прорези
const slotPart=T=>{const W=1350,outer=[[0,0],[W,0],[W,T-40],[W-20,T],[20,T],[0,T-40]],cy=T/2;
  const ring=(r)=>[[350,cy-r],[1000,cy-r,1],[1000,cy+r],[350,cy+r,1]];   // прорезь: две прямые и две полуокружности (bulge)
  return dxf([outer,ring(150),ring(110)],[]);};
r=GEO.compare(slotPart(609),slotPart(610),0.01,null,false);
const topEdge=r.a.runs.some(q=>q.y.some(y=>y>r.A.bbox[3]-45));   // у верхнего края (скосы и верх) отличий быть не должно
console.log('прорезь посередине: мест',r.clusters.length,'верхний край отличается?',topEdge);
if(topEdge)errs.push('совмещение по контуру, а не по прорези');
// 3) та же деталь, повёрнутая на 90° — по-прежнему совпадает
const rot=dxf([[[0,0],[0,1400],[-200,1400],[-200,0]],[[-120,60],[-120,100],[-130,100],[-130,60]]],[[-40,100,5],[-40,700,5],[-40,1300,5],[-160,200,4]]);
r=GEO.compare(A,rot,0.01,null,false);console.log('поворот 90°:',r.same);if(!r.same)errs.push('поворот 90°');
console.log('errors',JSON.stringify(errs));
