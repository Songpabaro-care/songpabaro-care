# 💬 떠 있는 채팅창: 🏥(인투벳으로)·🏠(케어 노트로) 두 버튼이 항상 같이 보이는지 (http.server 8123 후 실행)
import asyncio,sys,re
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1200,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        vis=lambda i:"(()=>{const e=document.getElementById('%s');return !!e&&getComputedStyle(e).display!=='none'})()"%i
        await pg.evaluate("document.getElementById('fchat').style.display='';document.getElementById('fchat').classList.add('pip');try{fcInit()}catch(e){}")
        both=lambda:pg.evaluate(vis('fcIv')+'&&'+vis('fcHome'))
        chk('처음엔 🏥·🏠 둘 다 보임',await both())
        await pg.evaluate("document.getElementById('fcIv').click()");await pg.wait_for_timeout(200)
        chk('🏥 눌러도 둘 다 보임',await both())
        await pg.evaluate("document.getElementById('fcHome').click()");await pg.wait_for_timeout(200)
        chk('🏠 눌러도 둘 다 보임',await both())
        print('errors',errs,'bad',len(bad));await b.close()
        sys.exit(0 if not bad and not errs else 1)
asyncio.run(main())
