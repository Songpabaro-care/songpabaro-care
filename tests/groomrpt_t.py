# 🐕 보호자 결과지(report.html)에 미용 후 확인(옆모습 그림 + 이상 부위 번호) 그려지는지 · 저장소 폴더에서 서버: python3 -m http.server 8123 후 실행
import asyncio,sys
from playwright.async_api import async_playwright
SHOT=len(sys.argv)>1
async def main():
    bad=[];errs=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg=await b.new_page(viewport={'width':900,'height':900})
        pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://127.0.0.1:8123/report.html?embed=1&no=1');await pg.wait_for_timeout(600)
        async def h():
            return await pg.evaluate("window._cv?window._cv.height:0")
        await pg.evaluate("GROOM=null;draw()");h0=await h()
        if await pg.locator('#gmon').evaluate("e=>getComputedStyle(e.parentElement).display")!='none': bad.append('체크칸이 데이터 없는데 보임')
        await pg.evaluate("GROOM={n:13,total:13,items:[]};draw()");h1=await h()
        if h1<=h0: bad.append('정상 문구 칸이 안 생김')
        await pg.evaluate("GROOM={n:13,total:13,items:[{z:'oral',t:'구강 · 구취 심함 / 치석 2'},{z:'pat',t:'왼쪽 슬개골 · G2'},{z:'toeF',t:'왼앞발 · 발가락 사이 붉음'},{z:'toeF',t:'오른앞발 · 발톱 손상'}]};draw()");h2=await h()
        if h2<=h0+300: bad.append('그림 칸이 안 생김 %d %d'%(h0,h2))
        if SHOT: await pg.locator('#out').screenshot(path='/tmp/groomrpt.png')
        await pg.evaluate("document.getElementById('gmon').checked=false;draw()")
        if await h()!=h0: bad.append('체크 끄면 사라져야 함')
        await b.close()
    print('errors',errs,'bad',bad)
asyncio.run(main())
