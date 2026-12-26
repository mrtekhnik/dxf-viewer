# «Назад» и Esc по правилу: каждое окно — своя запись в истории; «Назад»/Esc закрывают только его, приложение остаётся;
# во время обработки «Назад» (popstate) — ни одного pushState; на главном экране Esc не перехватывается
import asyncio,sys,subprocess,os
sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import *
if not os.path.isdir('edge/A'): subprocess.run([sys.executable,'gen_edge.py'])
SPY="""(()=>{window._bad=0;window._push=0;let inPop=false;window.addEventListener('popstate',()=>{inPop=true;setTimeout(()=>inPop=false,30);},true);
  const P=history.pushState.bind(history);history.pushState=function(...a){window._push++;if(inPop)window._bad++;return P(...a);};})()"""
async def main():
  srv=subprocess.Popen('cd /tmp/claude-0/srv && python3 -m http.server 8765',shell=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); await asyncio.sleep(1)
  errs=[]
  try:
    async with async_playwright() as p:
      b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
      for mobile in (False,True):
        ctx=await b.new_context(viewport={'width':390,'height':800} if mobile else {'width':1500,'height':850},has_touch=mobile,is_mobile=mobile)
        pg=await ctx.new_page(); pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script(SPY)
        await setup(pg,'edge/A','edge/B',layout='grid')
        await pg.evaluate("window.rememberRoot=async()=>null;0")
        base=await pg.evaluate("history.length")
        alive=lambda: pg.evaluate("[location.pathname.includes('dxf-viewer'),!!document.getElementById('grid'),LAY.map(l=>l.id).join(',')]")
        async def chk(name,op,isopen,how,keep=''):
          await pg.evaluate(op+';0'); await pg.wait_for_timeout(500)
          o=await pg.evaluate(isopen)
          if not o: errs.append(f'{name}: не открылось'); return
          lay=await pg.evaluate("LAY.map(l=>l.id).join(',')")
          if how=='esc': await pg.keyboard.press('Escape')
          else: await pg.evaluate("history.back();0")
          await pg.wait_for_timeout(600)
          c=await pg.evaluate(isopen); a=await alive()
          print(('📱 ' if mobile else '')+name,how,'открыто:',lay,'→',a[2] or '—','| закрылось' if not c else '| НЕ закрылось')
          if c or not a[0] or not a[1]: errs.append(f'{name} {how}: {c} {a}')
          if keep and not await pg.evaluate(keep): errs.append(f'{name} {how}: закрылось лишнее')
        W=[('настройки','$("btnSet").click()',"!$('setPanel').hidden"),
           ('журнал','openLog()',"!$('logPanel').hidden"),
           ('история','$("btnHist").click()',"!$('histPanel').hidden"),
           ('справка','helpOpen()',"!$('helpPanel').hidden"),
           ('ярлыки','$("btnPins").click()',"!$('pinPanel').hidden")]
        if not mobile: W.append(('меню «Открыть»','$("btnOpen").click()',"!$('openMenu').hidden"))
        W.append(('просмотр','showItem(0);setFull(true)',"VW.full"))
        for n,o,i in W:
          for how in ('esc','back'): await chk(n,o,i,how)
        # окно поверх просмотра: «Назад» закрывает только его
        await pg.evaluate("showItem(0);setFull(true);0"); await pg.wait_for_timeout(500)
        if mobile:
          await chk('лист команд','$("mMore").click()',"document.body.classList.contains('mui-sheet')",'back',keep='VW.full')
        else:
          await chk('меню «Поделиться»','$("vShare").click()',"!$('shareMenu').hidden",'back',keep='VW.full')
          await chk('меню «Поделиться»','$("vShare").click()',"!$('shareMenu').hidden",'esc',keep='VW.full')
        await pg.evaluate("history.back();0"); await pg.wait_for_timeout(500)
        if await pg.evaluate("VW.full"): errs.append('просмотр после окна не закрылся «Назад»')
        if not mobile:
          # сравнение папок → просмотр пары → наложение: каждый «Назад» снимает по уровню
          await cmp(pg); await pg.evaluate("setFull(false);0"); await pg.wait_for_timeout(500)
          await pg.evaluate("cmpOpenFor(view.find(x=>x.name.includes('00.01')));0"); await pg.wait_for_timeout(3500)
          st=[await pg.evaluate("[LAY.map(l=>l.id).join(','),!!OV,VW.full,!!CMP]")]
          for i in range(3):
            await pg.evaluate("history.back();0"); await pg.wait_for_timeout(800)
            st.append(await pg.evaluate("[LAY.map(l=>l.id).join(','),!!OV,VW.full,!!CMP]"))
          print('сравнение по шагам',st); a=await alive()
          if st[-1][1:]!=[False,False,False] or not a[0]: errs.append('сравнение по шагам: '+str(st))
          # главный экран: Esc не перехватывается
          dp=await pg.evaluate("(()=>{const e=new KeyboardEvent('keydown',{key:'Escape',bubbles:true,cancelable:true});document.dispatchEvent(e);return e.defaultPrevented})()")
          print('Esc на главном экране перехвачен:',dp)
          if dp: errs.append('Esc на главном экране перехвачен')
        bad=await pg.evaluate("[window._bad,window._push,LAY.length,history.length]"); print('pushState в «Назад»:',bad[0],'всего pushState:',bad[1],'окон в стеке:',bad[2])
        if bad[0] or bad[2]: errs.append('pushState во время «Назад» / стек не пуст: '+str(bad))
        await ctx.close()
      await b.close()
  finally: srv.terminate()
  print('errors',errs)
asyncio.run(main())
