# рабочие папки: добавить корень, дерево по ▸, щелчок — открыть заказ без окна Chrome, подпапка открытого — переход, путь файла от рабочей папки
import asyncio,sys,subprocess
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); ctx=await b.new_context(viewport={'width':1400,'height':800},permissions=['clipboard-read','clipboard-write']); pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.add_init_script("localStorage.setItem('dxfv.set',JSON.stringify({tree:true}))")
      await pg.goto('http://localhost:8765/dxf-viewer/'); await pg.wait_for_timeout(800)
      await pg.evaluate(JS_PUT,['W',collect('work/W')])
      # OPFS-доступ в IndexedDB роняет Chrome без окна — «запомнить» подменяем
      await pg.evaluate("(async()=>{const r=await navigator.storage.getDirectory();window.__W=await r.getDirectoryHandle('W');window.showDirectoryPicker=async()=>window.__W;window.rememberRoot=async h=>h.name==='W'?'w1':'r-'+h.name;})()")
      vis=await pg.evaluate("[!$('btnTree').hidden,!$('workSec').hidden,$('workBody').textContent]"); print('до',vis)
      await pg.evaluate("$('btnWork').click();0"); await pg.wait_for_timeout(1200)
      rows=await pg.evaluate("[...document.querySelectorAll('#workBody .wr')].map(r=>r.textContent)"); print('дерево',rows)
      if rows[:4]!=['▾🗄 W✕','▸Архив','▸Заказ1','▸Заказ2']: errs.append('дерево: '+str(rows))
      if await pg.evaluate("JSON.stringify(SET.work)")!='["w1"]': errs.append('не запомнилась')
      await pg.locator('#workBody .wr',has_text='Заказ1').click(); await pg.wait_for_timeout(2000)
      r=await pg.evaluate("[items.map(x=>x.path).sort(),WORK.cur&&WORK.cur.path,document.querySelector('#workBody .wr.here')&&document.querySelector('#workBody .wr.here').textContent,!$('treeBody').hidden]"); print('открыт',r)
      if len(r[0])!=2 or r[1]!=['Заказ1'] or 'Заказ1' not in str(r[2]) or r[3]: errs.append('открытие: '+str(r))   # второе дерево «Папки» скрыто — всё в рабочем
      # раскрыть открытый заказ и щёлкнуть его подпапку — переход внутри, без перечитывания
      await pg.locator('#workBody .wr',has_text='Заказ1').locator('.cr').click(); await pg.wait_for_timeout(800)
      await pg.evaluate("window._n=0;const f=openDirHandle;window.openDirHandle=async h=>{window._n++;return f(h)};0")
      await pg.locator('#workBody .wr',has_text='PDF').click(); await pg.wait_for_timeout(600)
      r=await pg.evaluate("[curDir,window._n,view.map(x=>x.name)]"); print('подпапка',r)
      if r[0]!='Заказ1/PDF' or r[1]!=0: errs.append('подпапка: '+str(r))
      # переход в подпапку не из дерева (значок папки, путь) — дерево идёт следом
      await pg.evaluate("setDir('');0"); await pg.wait_for_timeout(300); await pg.evaluate("setDir('Заказ1/PDF');0"); await pg.wait_for_timeout(600)
      h=await pg.evaluate("[document.querySelector('#workBody .wr.here')&&document.querySelector('#workBody .wr.here').textContent,document.querySelector('#workBody .wr.opened')&&document.querySelector('#workBody .wr.opened').textContent]"); print('дерево следом',h)
      if not h[0] or 'PDF' not in h[0] or 'Заказ1' not in str(h[1]): errs.append('дерево не идёт за просмотром: '+str(h))
      cr=await pg.evaluate("[...document.querySelectorAll('#status a.crumb')].map(a=>a.textContent)"); print('путь',cr)
      if cr[:2]!=['W','Заказ1']: errs.append('путь от рабочей папки: '+str(cr))
      # последний щелчок главный: медленное чтение Архива отменяется щелчком по Заказ2
      await pg.evaluate("(()=>{const f=fsOp;window.fsOp=async(l,fn)=>{if(String(l).includes('Архив'))await new Promise(r=>setTimeout(r,1500));return f(l,fn);};})()")
      await pg.locator('#workBody .wr',has_text='Архив').click(); await pg.wait_for_timeout(200)
      await pg.locator('#workBody .wr',has_text='Заказ2').click(); await pg.wait_for_timeout(4000)
      r=await pg.evaluate("[items.map(x=>x.path),WORK.cur&&WORK.cur.path]"); print('последний щелчок',r)
      if r!=[['Заказ2/АЮИА.100-01.02-St-3-K2.dxf'],['Заказ2']]: errs.append('открылась не последняя: '+str(r))
      r=await pg.evaluate("[items.map(x=>x.path),WORK.cur.path,$('btnTree').hidden,$('tree').hidden]"); print('заказ2',r)
      if r[0]!=['Заказ2/АЮИА.100-01.02-St-3-K2.dxf'] or r[1]!=['Заказ2'] or r[3]: errs.append('заказ2: '+str(r))
      # обновление дерева: новая папка на диске появляется по F5, удалённая исчезает
      await pg.evaluate("(async()=>{await window.__W.getDirectoryHandle('Заказ3',{create:true});await window.__W.removeEntry('Архив',{recursive:true});})()")
      await pg.keyboard.press('F5'); await pg.wait_for_timeout(1500)
      rows=await pg.evaluate("[...document.querySelectorAll('#workBody .wr')].map(r=>r.textContent)"); print('после F5',rows)
      if not any('Заказ3' in r for r in rows) or any('Архив' in r for r in rows): errs.append('дерево не обновилось: '+str(rows))
      # свернуть / развернуть
      await pg.click('#workFold'); await pg.wait_for_timeout(300)
      n1=await pg.evaluate("document.querySelectorAll('#workBody .wr').length")
      await pg.evaluate("setDir('');0"); await pg.click('#workExp'); await pg.wait_for_timeout(800)
      n2=await pg.evaluate("[...document.querySelectorAll('#workBody .wr')].map(r=>r.textContent)"); print('свернуть/развернуть',n1,n2)
      if not n2 or n1>len(n2): errs.append(f'развернуть: {n1} {n2}')
      # путь файла: путь рабочей папки задан один раз
      await pg.evaluate("showItem(0);setFull(true);0"); await pg.wait_for_timeout(800)
      await pg.click('#vShare'); await pg.click('#shPath'); await pg.wait_for_timeout(200)
      q=await pg.evaluate("$('shPathQ').textContent"); print('вопрос',q[:60])
      if 'рабочая папка «W»' not in q: errs.append('спросил не про рабочую папку: '+q)
      await pg.fill('#shPathIn','\\\\srv\\Проекты\\W'); await pg.click('#shPathOk'); await pg.wait_for_timeout(300)
      c=await pg.evaluate("navigator.clipboard.readText()"); print('путь',c)
      if c!='\\\\srv\\Проекты\\W\\Заказ2\\АЮИА.100-01.02-St-3-K2.dxf': errs.append('путь: '+c)
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
