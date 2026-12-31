# сравнение папок: пары DXF по контуру, когда номера разные или их нет
import asyncio,sys,subprocess,os
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
if not os.path.isdir('geo/A'): subprocess.run([sys.executable,'gen_edge.py'])
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1400,'height':800}); pg.on('pageerror',lambda e:errs.append(str(e)))
      await setup(pg,'geo/A','geo/B',layout='list'); await cmp(pg); await pg.evaluate("if(VW.full)setFull(false);0"); await pg.wait_for_timeout(5000)
      r=await pg.evaluate("Object.fromEntries(items.map(a=>{const c=CMP.map.get(a)||{};return [a.name.slice(0,22),[c.st,c.b?c.b.name:null,c.gpick||false,cmpShort(a,c)]]}))")
      for k,v in r.items(): print(k,v)
      o=await pg.evaluate("CMP.onlyB.map(b=>b.name)"); print('только там',o)
      e1=r.get('АЮИА.500-01.00.00.01-S');e2=r.get('АЮИА.500-01.00.00.02-S');e3=r.get('АЮИА.500-01.00.00.03-S')
      if not e1 or e1[0]!='ren' or e1[1]!='Кронштейн старый.dxf' or not e1[2]: errs.append('тот же контур: '+str(e1))
      if not e2 or e2[0]!='diff' or 'АЮИА.311' not in str(e2[1]) or 'по контуру' not in e2[3]: errs.append('близкая: '+str(e2))
      if not e3 or e3[1]: errs.append('без пары: '+str(e3))
      if o!=['Фланец.dxf']: errs.append('только там: '+str(o))
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
