# 🫀 CPR 화면이 빈 채로 남아 못 닫던 문제: 환축을 못 찾으면 열지 않고, 그리다 오류가 나도 닫기 버튼이 있는 안내가 뜸 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/rcblank_t.py
import re,asyncio,sys
from playwright.async_api import async_playwright
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':412,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("rcOpen('nope')")
        check('없는 환축이면 CPR 화면을 열지 않음',await pg.evaluate("!document.querySelector('#rcM.open')"))
        await pg.evaluate("S.p.care=[{id:'a1',name:'가나',species:'dog',bw:'5',category:'입원',tasks:[],logs:[]}];rcOpen('a1')")
        check('정상이면 CPR 화면이 뜸',await pg.evaluate("document.querySelector('#rcM.open')&&document.querySelector('#rcM').innerText.includes('CPR')"))
        await pg.evaluate("S.p.care=[];rcRender()")
        t=await pg.evaluate("document.querySelector('#rcM').innerText")
        check('환축이 사라지면 안내 + 닫기',('찾지 못' in t) and await pg.evaluate("!!document.querySelector('#rcM [data-act=rcclose]')"),t.replace('\n',' / '))
        await pg.evaluate("S.p.care=[{id:'a1',name:'가나',bw:'5',category:'입원'}];S.p.care[0].rc={start:Date.now(),cyc:Date.now(),ev:null};rcRender()")
        t=await pg.evaluate("document.querySelector('#rcM').innerText")
        check('그리다 오류가 나도 닫기 버튼',('그리지 못' in t) and await pg.evaluate("!!document.querySelector('#rcM [data-act=rcclose]')"),t.replace('\n',' / '))
        await pg.evaluate("document.querySelector('#rcM [data-act=rcclose]').click()")
        check('닫기 누르면 닫힘',await pg.evaluate("!document.querySelector('#rcM.open')"))
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
