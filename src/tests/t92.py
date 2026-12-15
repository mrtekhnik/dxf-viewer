# подписи на кнопках вверху: авто / только значки / всегда подписи; размер кнопок
import asyncio,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); ctx=await b.new_context(viewport={'width':1900,'height':800}); pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto('http://localhost:8765/dxf-viewer/'); await pg.wait_for_timeout(800)
      st=lambda: pg.evaluate("[getComputedStyle(document.querySelector('header .lbl')).display,getComputedStyle($('btnSet')).fontSize,(()=>{const g=[...document.querySelector('header').children].filter(x=>x.offsetParent);return Math.max(...g.map(x=>x.offsetTop))-g[0].offsetTop>8})()]")
      a=await st(); print('авто',a)
      if a[0]=='none' or a[2]: errs.append('авто: '+str(a))
      async def setv(id,v): await pg.evaluate(f"$('{id}').value='{v}';$('{id}').dispatchEvent(new Event('change'));0"); await pg.wait_for_timeout(200)
      await setv('sHdrLbl','icons'); i=await st(); print('значки',i)
      if i[0]!='none': errs.append('значки: '+str(i))
      await setv('sHdrSz','xl'); x=await st(); print('крупные',x)
      if float(x[1][:-2])<=float(i[1][:-2]): errs.append('размер: '+str(x))
      await setv('sHdrLbl','labels'); await pg.set_viewport_size({'width':1100,'height':800}); await pg.wait_for_timeout(400); l=await st(); print('подписи',l)
      if l[0]=='none' or not l[2]: errs.append('подписи: '+str(l))
      await pg.reload(); await pg.wait_for_timeout(800); r=await pg.evaluate("[SET.hdrLbl,SET.hdrSz,document.body.className]"); print('после перезагрузки',r)
      if r[0]!='labels' or 'hi-xl' not in r[2]: errs.append('не запомнилось: '+str(r))
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
