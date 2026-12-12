# 빠른검진 모드: 검진 카드를 열면 파트 고르기부터 → 고른 파트 탭만 → ＋ 파트 바꾸기 / 이미 검진 중인 카드는 그대로
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
TABS="[...document.querySelectorAll('.otabs .otab')].map(b=>b.dataset.c).filter(c=>c&&c!=='__abn')"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("localStorage.removeItem('pqLast')")
        await pg.evaluate("""()=>{S.p.checkup=[{id:'c1',name:'새카드',chartNo:'11',species:'dog',category:'검진'},{id:'c2',name:'진행중',chartNo:'12',species:'dog',category:'검진',pe:{wt:'5',mm:'pink'}}];S.live={checkup:true};S.cached={}}""")
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(500)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        chk('새 카드: 파트 고르기 화면이 먼저 나옴',await pg.evaluate("!!document.querySelector('[data-act=pqgo]')"))
        chk('새 카드: 파트 탭 줄은 아직 안 보임',await pg.evaluate("document.querySelectorAll('.otabs .otab').length===0"))
        await pg.evaluate("document.querySelector('[data-act=pqtog][data-c=Eye]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-act=pqtog][data-c=Dent]').click()");await pg.wait_for_timeout(200)
        chk('기본 PE + 눈·치과 = 3개 파트로 시작 버튼',await pg.evaluate("document.querySelector('[data-act=pqgo]').textContent.includes('3개')"))
        await pg.evaluate("document.querySelector('[data-act=pqgo]').click()");await pg.wait_for_timeout(400)
        t=await pg.evaluate(TABS)
        chk('시작 뒤: 고른 3개 파트만 탭에 있음 '+str(t),all(x in t for x in ['PE','Eye','Dent']) and not any(x in t for x in ['Ear','Ortho','Neuro','Skin/LN','Abd/UG']))
        chk('시작 뒤: 첫 파트(PE)가 열려 있음',await pg.evaluate("S.oCat==='PE'"))
        chk('카드에 고른 파트가 저장됨(p.pq)',await pg.evaluate("JSON.stringify(find('checkup','c1').pq)")=='["PE","Eye","Dent"]')
        chk('다음에 쓸 기본값이 기기에 기억됨',await pg.evaluate("localStorage.getItem('pqLast')")=='["PE","Eye","Dent"]')
        await pg.evaluate("document.querySelector('[data-act=pqedit]').click()");await pg.wait_for_timeout(300)
        chk('＋ 파트 바꾸기: 다시 고르기, 기존 선택이 켜져 있음',await pg.evaluate("document.querySelectorAll('[data-act=pqtog].sel').length===3"))
        await pg.evaluate("document.querySelector('[data-act=pqall]').click()");await pg.wait_for_timeout(400)
        t=await pg.evaluate(TABS)
        chk('전체 파트 보기: 8개 파트가 다 보임',all(x in t for x in ['PE','Eye','Ear','Dent','Ortho','Abd/UG','Neuro','Skin/LN']))
        # 이미 검진 중인 카드(값이 있음)는 예전처럼 전체 탭
        await pg.evaluate("S.sel.checkup='c2';S.oCat='PE';render()");await pg.wait_for_timeout(400)
        chk('검진 중인 카드: 고르기 화면 없이 바로 전체 탭',await pg.evaluate("!document.querySelector('[data-act=pqgo]')") and len(await pg.evaluate(TABS))>=8)
        # 아무것도 안 고르면 시작 못 함
        await pg.evaluate("S.sel.checkup='c1';find('checkup','c1').pq=undefined;S.pqSel=null;localStorage.setItem('pqLast','[\"PE\"]');render()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=pqtog][data-c=PE]').click()");await pg.wait_for_timeout(200)
        chk('0개 선택: 시작 버튼이 꺼짐',await pg.evaluate("document.querySelector('[data-act=pqgo]').disabled"))
        print('bad',len(bad),'errors',errs)
        await b.close()
asyncio.run(main())
