# 👁 각막 병변 종류(궤양·칼슘 침착·지질 침착·반흔) 고르기 + 눈 검사 칸 OD 먼저 — python3 -m http.server 8123 후 실행
import re,asyncio
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':1100});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.p.checkup=[{id:'e1',name:'눈이',chartNo:'31',species:'dog',category:'검진'}];S.live={checkup:true};S.cached={}}""")
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(400)
        await pg.evaluate("S.sel.checkup='e1';S.oCat='Eye';S.pqOpen=null;find('checkup','e1').pq=['Eye'];render();const g=document.getElementById('gate');if(g)g.classList.remove('open')");await pg.wait_for_timeout(500)
        # 눈 검사 칸: 오른눈(OD)이 왼쪽(먼저)
        chk('눈 검사 칸 라벨이 OD / OS 순서',await pg.evaluate("[...document.querySelectorAll('.prow label small')].some(e=>e.textContent.trim()==='OD / OS')") and not await pg.evaluate("[...document.querySelectorAll('.prow label small')].some(e=>e.textContent.trim()==='OS / OD')"))
        chk('각 행에서 OD 칸이 먼저(왼쪽)',await pg.evaluate("(()=>{const r=[...document.querySelectorAll('.prow')].find(x=>/OD \\/ OS/.test(x.textContent));if(!r)return false;const g=r.querySelector('.g2');const f=g.children[0];return /_b|OD/.test(f.innerHTML)})()"))
        # 왼눈(OS)에 그림 → 팝업 → 종류 고르기
        await pg.evaluate("document.querySelector('.eysvg[data-s=\"a\"]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=\"a\"]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        X=lambda u:box['x']+box['w']*u/100;Y=lambda v:box['y']+box['h']*v/100
        await pg.mouse.move(X(40),Y(40));await pg.mouse.down()
        for u,v in [(50,38),(56,46),(50,54),(42,50)]: await pg.mouse.move(X(u),Y(v),steps=3)
        await pg.mouse.move(X(40),Y(42),steps=3);await pg.mouse.up();await pg.wait_for_timeout(700)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('그리면 처음엔 궤양',pe.get('ulcer_a')=='+')
        chk('팝업에 병변 종류 4개',await pg.evaluate("document.querySelectorAll('#eyp [data-act=eytype]').length")==4)
        chk('궤양일 땐 깊이·형광염색 보임',await pg.evaluate("/깊이/.test(document.getElementById('eyp').innerText) && /형광염색/.test(document.getElementById('eyp').innerText)"))
        await pg.click('#eyp [data-act=eytype][data-k=ccal]');await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('칼슘 침착 선택 → ccal + · 궤양 꺼짐',pe.get('ccal_a')=='+' and not pe.get('ulcer_a'))
        chk('궤양 전용 항목(깊이)은 숨김·형광염색은 항상 보임',await pg.evaluate("!/깊이/.test(document.getElementById('eyp').innerText) && /염색 안 됨/.test(document.getElementById('eyp').innerText)"))
        chk('차트 줄에 칼슘 침착',await pg.evaluate("eyLines(find('checkup','e1').pe,'a').some(x=>/칼슘 침착/.test(x))"))
        await pg.click('#eyp [data-act=eytype][data-k=cspot]');await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('반흔으로 바꾸면 칼슘은 꺼짐',pe.get('cspot_a')=='+' and not pe.get('ccal_a'))
        await pg.click('#eyp [data-act=eyset][data-k=fluo][data-v="-"]');await pg.wait_for_timeout(200)
        chk('반흔+염색 안 됨 → 영문 차트 Corneal scar·fluorescein-negative',await pg.evaluate("(()=>{const c=OSC.find(x=>x.t==='Eye');const a=lnGroups(c,find('checkup','e1')).at.ulcer||[];return a.some(x=>/Corneal scar/.test(x)&&/fluorescein-negative/.test(x)&&!/ulcer/.test(x))})()"))
        await pg.click('#eyp [data-act=eytype][data-k=clip]');await pg.wait_for_timeout(200)
        chk('지질 침착 선택',await pg.evaluate("find('checkup','e1').pe.clip_a==='+' && !find('checkup','e1').pe.cspot_a"))
        await pg.click('#eyp [data-act=eytype][data-k=clip]');await pg.wait_for_timeout(200)
        chk('같은 걸 다시 누르면 해제 → 그림 있으니 궤양으로',await pg.evaluate("!find('checkup','e1').pe.clip_a && find('checkup','e1').pe.ulcer_a==='+'"))
        await pg.click('#eyp [data-act=eytype][data-k=ccal]');await pg.click('#eyp [data-act=eyclose]');await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').click()");await pg.wait_for_timeout(200)
        chk('바깥 지우기: 첫 클릭은 확인만',await pg.evaluate("!!find('checkup','e1').pe.ccal_a"))
        await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').click()");await pg.wait_for_timeout(300)
        chk('확인 후 지우기 → 종류까지 전부 비움',await pg.evaluate("!find('checkup','e1').pe.ccal_a && !find('checkup','e1').pe.eyd_a"))
        chk('다른 눈(OD)은 영향 없음',await pg.evaluate("!find('checkup','e1').pe.ccal_b && !find('checkup','e1').pe.eyd_b"))
        print('errors',errs,'bad',len(bad));await b.close()
    import sys;sys.exit(0 if not bad and not errs else 1)
asyncio.run(main())
