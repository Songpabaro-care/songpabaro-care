# 💬 떠 있는 채팅창: 🏥(인투벳으로)·🏠(케어 노트로)를 한 번에 하나만 보여주고, 누르면 반대로 바뀌는지 (http.server 8123 후 실행)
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
        chk('처음엔 🏥만 보임',await pg.evaluate(vis('fcIv')) and not await pg.evaluate(vis('fcHome')))
        await pg.evaluate("document.getElementById('fcIv').click()");await pg.wait_for_timeout(200)
        chk('🏥 누르면 🏠만 보임',await pg.evaluate(vis('fcHome')) and not await pg.evaluate(vis('fcIv')))
        await pg.evaluate("document.getElementById('fcHome').click()");await pg.wait_for_timeout(200)
        chk('🏠 누르면 다시 🏥만 보임',await pg.evaluate(vis('fcIv')) and not await pg.evaluate(vis('fcHome')))
        await pg.evaluate("fcNav('iv');window.dispatchEvent(new Event('focus'))")
        chk('케어 노트 창이 다시 앞에 오면 🏥로 돌아옴',await pg.evaluate(vis('fcIv')) and not await pg.evaluate(vis('fcHome')))
        print('errors',errs,'bad',len(bad));await b.close()
        sys.exit(0 if not bad and not errs else 1)
asyncio.run(main())
