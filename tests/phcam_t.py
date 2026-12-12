# 📷를 누르면: 터치 기기(폰·태블릿)는 바로 카메라(파일 선택창)가 열리고, PC는 열리지 않는지
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio
from playwright.async_api import async_playwright
async def run(b,touch):
    ctx=await b.new_context(viewport={'width':820,'height':1100},has_touch=touch,is_mobile=touch)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'^https://'),lambda r:r.abort())
    await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
    await pg.evaluate("()=>{S.p.care=[{id:'h1',name:'초코',chartNo:'1',species:'dog',category:'입원'}];window.__clicks=0;const o=HTMLInputElement.prototype.click;HTMLInputElement.prototype.click=function(){if(this.type==='file'&&this.hasAttribute('capture'))window.__clicks++;return o.call(this)}}")
    coarse=await pg.evaluate("matchMedia('(pointer:coarse)').matches")
    await pg.evaluate("phOpen('care','h1')");await pg.wait_for_timeout(300)
    n=await pg.evaluate("window.__clicks");op=await pg.evaluate("$('#phM').classList.contains('open')")
    await ctx.close();return coarse,n,op,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        bad=0
        for touch in (True,False):
            coarse,n,op,errs=await run(b,touch)
            ok=op and n==(1 if coarse else 0) and not errs
            print('OK ' if ok else 'BAD','touch' if touch else 'pc','coarse',coarse,'camera clicks',n,'sheet open',op,errs);bad+=not ok
        print('bad',bad);await b.close()
asyncio.run(main())
