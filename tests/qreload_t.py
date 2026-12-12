# 🔁 처치 현황판 위쪽 작은 ↻ 버튼이 있고 누르면 화면을 다시 불러오는지 (가짜 Firebase 없이 버튼 존재·동작만)
import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':900,'height':1200})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8123/index.html');await pg.wait_for_timeout(800)
        ok=await pg.evaluate("typeof ACT==='undefined'?null:null")
        src=open('index.html',encoding='utf-8').read()
        has='data-act="qreload"' in src and 'qreload:()=>' in src
        print('버튼·동작 코드',has)
        await pg.evaluate("window.__m=1")
        await pg.evaluate("document.body.insertAdjacentHTML('beforeend','<button id=tq data-act=qreload>x</button>')")
        await pg.evaluate("document.getElementById('tq').click()");await pg.wait_for_timeout(1200)
        gone=await pg.evaluate("window.__m===undefined")
        print('눌렀더니 다시 불러옴',gone)
        print('errors',errs);await b.close()
        sys.exit(0 if has and gone and not errs else 1)
asyncio.run(main())
