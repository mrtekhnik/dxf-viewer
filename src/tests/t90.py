# сравнение: «здесь» вместо «нов», DXF/PDF/вместе в строке сравнения, ⚠ разные имена в сравнении контуров, 📁 папка с диска в «Сравнить с…»
import asyncio,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1400,'height':800}); pg.on('pageerror',lambda e:errs.append(str(e)))
      await setup(pg,'cmp4/A','cmp4/B',layout='list'); await cmp(pg); await pg.evaluate("setFull(false);0"); await pg.wait_for_timeout(500)
      t=await pg.evaluate("[CMP_TXT.new,$('cmpInfo').textContent,[...$('cmpFilter').options].map(o=>o.textContent).join('|')]"); print(t)
      if t[0]!='здесь' or 'нов —' in t[2]: errs.append('подпись «нов»: '+str(t))
      # DXF / PDF / вместе
      await pg.click('#cmpType button[data-t="pdf"]'); await pg.wait_for_timeout(400)
      r=await pg.evaluate("[$('typeSel').value,new Set(view.map(x=>x.type)).size===1&&view[0].type,$('cmpOnlyBtn').textContent,[...$('cmpType').children].map(b=>b.classList.contains('on'))]"); print('PDF',r)
      if r[0]!='pdf' or r[1]!='pdf' or r[3]!=[False,True,False]: errs.append('PDF: '+str(r))
      await pg.click('#cmpType button[data-t="dxf"]'); await pg.wait_for_timeout(400)
      r=await pg.evaluate("[$('typeSel').value,[...new Set(view.map(x=>x.type))]]"); print('DXF',r)
      if r!=['dxf',['dxf']]: errs.append('DXF: '+str(r))
      await pg.click('#cmpType button[data-t=""]'); await pg.wait_for_timeout(300)
      # ⚠ имена разные: 00.02-K1 ⇄ 00.02-K2
      await pg.evaluate("cmpOpenFor(view.find(x=>x.name.includes('00.02-St')));0"); await pg.wait_for_timeout(3000)
      nm=await pg.evaluate("[$('ovNames').hidden,$('ovNames').textContent]"); print('имена',nm)
      nd=await pg.evaluate("[nameDiffTxt('Короб верхний.dxf','Короб нижний.dxf'),nameDiffTxt('А-1,5-k1-form.dxf','А-1,5-k1 form.dxf'),nameChanges({name:'АЮИА.1 Пластина-flat.dxf',type:'pdf'},{name:'АЮИА.1 Пластина.dxf',type:'pdf'}).length]"); print('отличие имён',nd)
      if nd[0]!='верхний / нижний' or nd[1]!='разделитель «-» / пробел': errs.append('отличие имён: '+str(nd))
      if nm[0] or 'количество' not in nm[1]: errs.append('пометка имён: '+str(nm))
      await pg.click('#vClose'); await pg.wait_for_timeout(300)
      # 📁 папка с диска
      await pg.evaluate("(()=>{const a=items.find(x=>x.name.includes('00.04-St'));showItem(view.indexOf(a));setFull(true);})()"); await pg.wait_for_timeout(800)
      await pg.keyboard.press('v'); await pg.wait_for_timeout(500)
      n0=await pg.evaluate("PICK.list.length")
      await pg.evaluate(JS_PUT,['X',collect('cmp3/B')]); await pg.evaluate("(async()=>{const r=await navigator.storage.getDirectory();window.__X=await r.getDirectoryHandle('X');window.showDirectoryPicker=async()=>window.__X;})()"); await pg.click('#pickDir'); await pg.wait_for_timeout(3000)
      r=await pg.evaluate("[PICK.list.length,PICK.list.filter(r=>r.disk).length,$('pickList').firstChild.textContent,$('pickInfo').textContent,[...$('pickList').children].map(x=>x.textContent)]"); print('папка',n0,r)
      if r[1]<2 or 'Добавлено' not in r[3] or not any('📁' in x for x in r[4]): errs.append('папка с диска: '+str(r))
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
