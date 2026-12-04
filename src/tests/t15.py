import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg=await b.new_page(viewport={'width':1400,'height':820})
    await pg.add_init_script("try{const s=JSON.parse(localStorage.getItem('dxfv.set')||'{}');if(s.click===undefined){s.click='1';localStorage.setItem('dxfv.set',JSON.stringify(s))}}catch(e){}")
    errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    await pg.goto('file:///home/claude/dxf-viewer.html'); await pg.set_input_files('#inFolder','tree/Изделие 320'); await pg.wait_for_timeout(1500)
    print('TREE:', (await pg.inner_text('#treeBody')).replace('\n',' '))
    await pg.locator('.tr', has_text='02 Рама').locator('.cr').click(); await pg.wait_for_timeout(200)
    print('collapsed:', (await pg.inner_text('#treeBody')).replace('\n',' '))
    await pg.locator('.tr', has_text='02 Рама').locator('.cr').click(); await pg.wait_for_timeout(200)
    await pg.locator('.tr', has_text='02.01 Боковина').click(); await pg.wait_for_timeout(1500)
    print('status:', await pg.inner_text('#status')); print('tiles:', await pg.locator('#grid .tile .nm').all_inner_texts())
    await pg.screenshot(path='s_tree.png')
    await pg.evaluate("$(SET.layout==='list'?'btnGrid':'btnList').click()"); await pg.wait_for_timeout(1200); await pg.screenshot(path='s_tree_expl.png')
    await pg.locator('.tr.all').click(); await pg.wait_for_timeout(500); print('all:', await pg.locator('#grid .tile').count())
    # телефон: в Chrome 158 выбор папки через <input webkitdirectory> в узком окне виснет — папка кладётся в OPFS и открывается как с диска
    import sys; sys.path.insert(0,'/tmp/claude-0/t'); from cmpx import JS_PUT,collect
    b2=await p.chromium.launch(executable_path='/usr/bin/google-chrome'); pg2=await b2.new_page(viewport={'width':390,'height':800},is_mobile=True,has_touch=True)
    await pg2.add_init_script("try{const s=JSON.parse(localStorage.getItem('dxfv.set')||'{}');if(s.click===undefined){s.click='1';localStorage.setItem('dxfv.set',JSON.stringify(s))}}catch(e){}")
    await pg2.goto('http://localhost:8765/dxf-viewer/'); await pg2.wait_for_timeout(800)
    await pg2.evaluate(JS_PUT,['Изделие 320',collect('tree/Изделие 320')]); await pg2.evaluate("(async()=>{const r=await navigator.storage.getDirectory();window.rememberRoot=async()=>null;await openDirHandle(await r.getDirectoryHandle('Изделие 320'));})()"); await pg2.wait_for_timeout(1500)
    print('mobile tree visible before:', await pg2.is_visible('#tree')); await pg2.tap('#mHMenu'); await pg2.wait_for_timeout(300); await pg2.tap('#btnTree'); await pg2.wait_for_timeout(300)
    print('after tap:', await pg2.is_visible('#tree')); await pg2.screenshot(path='s_tree_m.png')
    await pg2.locator('.tr', has_text='03 Крышка').tap(); await pg2.wait_for_timeout(500)
    print('after choose:', await pg2.is_visible('#tree'), await pg2.locator('#grid .tile').count())
    print('errors:', errs); await b.close()
asyncio.run(main())
