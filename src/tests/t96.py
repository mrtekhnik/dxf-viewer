# рабочие папки, этап 2: ⇆ у папки — сравнить открытую (А) с этой (Б), подсветка А/Б; в «Сравнить с…» ⇆ добавляет файлы папки
import asyncio,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1400,'height':800}); pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.add_init_script("localStorage.setItem('dxfv.set',JSON.stringify({tree:true,click:'1'}))")
      await pg.goto('http://localhost:8765/dxf-viewer/'); await pg.wait_for_timeout(800)
      await pg.evaluate(JS_PUT,['W',collect('work/W')])
      await pg.evaluate("(async()=>{const r=await navigator.storage.getDirectory();window.__W=await r.getDirectoryHandle('W');window.showDirectoryPicker=async()=>window.__W;window.rememberRoot=async h=>h.name==='W'?'w1':null;window.knownPath=async h=>h.name;})()")
      await pg.evaluate("$('btnWork').click();0"); await pg.wait_for_timeout(1200)
      await pg.locator('#workBody .wr',has_text='Заказ1').click(); await pg.wait_for_timeout(2000)
      await pg.locator('#workBody .wr',has_text='Заказ1').locator('.cr').click(); await pg.wait_for_timeout(600)
      btn=lambda: pg.evaluate("Object.fromEntries([...document.querySelectorAll('#workBody .wr')].map(r=>[r.querySelector('.tn').textContent.replace(/открыта/,''),r.querySelector('.wcmp')?r.querySelector('.wcmp').title:'']))")
      bb=await btn(); print('⇆ у папок',bb)
      if bb.get('Заказ1') or bb.get('PDF') or bb.get('🗄 W') or 'Сравнить открытую' not in bb.get('Архив','') or 'Сравнить открытую' not in bb.get('Заказ2',''): errs.append('⇆ не там: '+str(bb))
      await pg.locator('#workBody .wr',has_text='Архив').hover(); await pg.locator('#workBody .wr',has_text='Архив').locator('.wcmp').click(); await pg.wait_for_timeout(2500)
      r=await pg.evaluate("[!!CMP,CMP&&CMP.name,CMP&&CMP.map.size,[...document.querySelectorAll('#workBody .wr.wa')].map(r=>r.textContent),[...document.querySelectorAll('#workBody .wr.wb')].map(r=>r.textContent),WORK.cur.path]"); print('сравнение из дерева',r)
      if not r[0] or r[1]!='Архив' or not r[2] or not any('Заказ1' in x for x in r[3]) or not any('Архив' in x for x in r[4]): errs.append('сравнение из дерева: '+str(r))
      if await pg.evaluate("VW.full"): await pg.evaluate("setFull(false);0")
      await pg.evaluate("cmpEnd();0"); await pg.wait_for_timeout(300)
      r=await pg.evaluate("document.querySelectorAll('#workBody .wr.wa,#workBody .wr.wb').length"); print('после выхода из сравнения подсветок',r)
      if r: errs.append('подсветка осталась')
      # сравнение из меню (не из дерева): папка Б тоже находится и подсвечивается
      await pg.evaluate("(async()=>{const a=await window.__W.getDirectoryHandle('Заказ2');await cmpFromHandle(a);})()"); await pg.wait_for_timeout(2500)
      r=await pg.evaluate("[...document.querySelectorAll('#workBody .wr.wb')].map(r=>r.textContent)"); print('Б из меню',r)
      if not any('Заказ2' in x for x in r): errs.append('Б из меню не подсвечена: '+str(r))
      if await pg.evaluate("VW.full"): await pg.evaluate("setFull(false);0")
      await pg.evaluate("cmpEnd();0"); await pg.wait_for_timeout(300)
      # «Сравнить с…»: ⇆ у папки добавляет её файлы в список
      await pg.evaluate("showItem(view.findIndex(x=>x.type==='dxf'));setFull(true);0"); await pg.wait_for_timeout(800)
      await pg.evaluate("pickOpen(curItem());0"); await pg.wait_for_timeout(800)
      n0=await pg.evaluate("PICK.list.length"); bb=await btn(); print('в «Сравнить с…»',n0,bb.get('Архив'))
      if 'Добавить файлы' not in str(bb.get('Архив')): errs.append('⇆ в «Сравнить с…»: '+str(bb))
      await pg.evaluate("[...document.querySelectorAll('#workBody .wr')].find(r=>r.textContent.includes('Архив')).querySelector('.wcmp').click();0"); await pg.wait_for_timeout(1500)
      n1=await pg.evaluate("[PICK.list.length,PICK.list.map(r=>r.it.path)]"); print('добавлено',n1)
      if n1[0]<=n0 and not any('Старое' in x for x in n1[1]): errs.append('файлы папки не добавились: '+str(n1))
      # ⚙ «⇆ в дереве: скрыть» — кнопок нет
      await pg.evaluate("pickClose();$('sWcmp').value='0';$('sWcmp').dispatchEvent(new Event('change'));0"); await pg.wait_for_timeout(300)
      n=await pg.evaluate("document.querySelectorAll('#workBody .wcmp').length"); print('⇆ после «скрыть»',n)
      if n: errs.append('⇆ не скрылась: '+str(n))
      await pg.evaluate("$('sWcmp').value='1';$('sWcmp').dispatchEvent(new Event('change'));0")
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
