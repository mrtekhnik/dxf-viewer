# сравнение DXF: кнопки «по верху / по низу», зеркальная пара в сравнении папок, время
import asyncio,sys,subprocess,os
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
if not os.path.isdir('edge/A'): subprocess.run([sys.executable,'gen_edge.py'])
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1400,'height':800}); pg.on('pageerror',lambda e:errs.append(str(e)))
      await setup(pg,'edge/A','edge/B',layout='list'); await cmp(pg); await pg.evaluate("setFull(false);0"); await pg.wait_for_timeout(2500)
      w=await pg.evaluate("(()=>{const a=items.find(x=>x.name.includes('00.02'));const c=CMP.map.get(a);return [c&&c.st,c&&c.why,cmpShort(a,c)]})()"); print('зеркальная в папках',w)
      if not w[1] or 'зеркальная' not in w[1]: errs.append('зеркальная пара: '+str(w))
      await pg.evaluate("cmpOpenFor(view.find(x=>x.name.includes('00.01')));0"); await pg.wait_for_timeout(4000)
      r=await pg.evaluate("[OV.ms,$('ovRes').textContent]"); print('авто',r)
      if r[0]>6000: errs.append('долго: '+str(r))
      for sd,idx in (('ovEdT',3),('ovEdB',1)):
        await pg.click('#'+sd); await pg.wait_for_timeout(2500)
        e=await pg.evaluate(f"(()=>{{const b=ovBBB();return [Math.abs(b[{idx}]-OV.res.bbA[{idx}])<0.01,!OV.D||OV.D.every((v,i)=>Math.abs(v-[1,0,0,1,0,0][i])<1e-9)]}})()"); print(sd,e)
        if not e[0]: errs.append(sd+': '+str(e))
      await pg.evaluate("cmpOpenFor(view.find(x=>x.name.includes('00.02')));0"); await pg.wait_for_timeout(3000)
      m=await pg.evaluate("$('ovRes').textContent"); print('зеркало',m)
      if 'Зеркальная' not in m: errs.append('зеркальная в сравнении: '+m)
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
