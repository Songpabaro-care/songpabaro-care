# 📏 이미 열린 측정 창이 있을 때 다시 열어도(앞으로 올리려고 같은 이름으로 열기) 창이 하나뿐이고 새로고침되지 않는지 (8123 서버 필요)
import re,glob,asyncio
from playwright.async_api import async_playwright
async def main():
    bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':800});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),lambda r:r.abort())
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        async with pg.expect_popup(timeout=8000) as pi:await pg.evaluate("vhsOpenW()")
        pop=await pi.value;await pop.wait_for_load_state();await pop.evaluate("window.__mark=123")
        await pg.evaluate("vhsOpenW()");await pg.wait_for_timeout(500)
        pages=[x for x in ctx.pages if 'vhs.html' in x.url]
        mark=await pop.evaluate("window.__mark")
        print('측정 창 수',len(pages),'표시값 유지',mark)
        if len(pages)!=1:bad.append('측정 창이 여러 개 열림 %d'%len(pages))
        if mark!=123:bad.append('측정 창이 새로고침됨')
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
