# 👁 눈 그림 차트: 각막 위에 마우스·손가락으로 그리면 위치·크기가 칸에 들어가고, 그리는 중 화면이 다시 그려져도 안 끊기는지
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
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
        chk('눈 탭에 그림이 2개(OD·OS)',await pg.evaluate("document.querySelectorAll('.eysvg').length===2"))
        chk('궤양 위치·시계·크기·깊이 칸이 있음',await pg.evaluate("['ulcloc','ulcclk','ulcpc','ulcsz','ulcdp'].every(k=>!!document.querySelector('[data-pe=\"'+k+'_a\"],[data-act][data-k=\"'+k+'_a\"]')||document.body.innerHTML.includes(k+'_a'))"))
        # 왼눈(OS, data-s=a) 오른쪽 위(약 2시 방향, 주변부)에 손으로 그리기: 가운데에서 바깥으로 큰 도형
        await pg.evaluate("document.querySelector('.eysvg[data-s=\"a\"]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=\"a\"]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        X=lambda u:box['x']+box['w']*u/100;Y=lambda v:box['y']+box['h']*v/100
        await pg.mouse.move(X(62),Y(30));await pg.mouse.down()
        for u,v in [(70,28),(76,34),(74,42),(66,42)]:
            await pg.mouse.move(X(u),Y(v),steps=4)
        # 그리는 중에 다른 기기 소식이 와서 화면을 다시 그리려는 상황
        await pg.evaluate("softRender()");await pg.wait_for_timeout(900)
        chk('그리는 중에는 화면이 다시 그려지지 않음(그림 요소 유지)',await pg.evaluate("!!document.querySelector('.eysvg[data-s=\"a\"] .eyt')"))
        await pg.mouse.move(X(62),Y(32),steps=3);await pg.mouse.up();await pg.wait_for_timeout(900)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        print('  pe',{k:v for k,v in pe.items() if k.startswith(('eyd','ulc'))})
        chk('그림이 저장됨(eyd_a)',bool(pe.get('eyd_a')) and '|' not in pe['eyd_a'])
        chk('궤양 + 로 자동 표시',pe.get('ulcer_a')=='+')
        chk('위치 peripheral/paracentral, 시계 방향 입력',pe.get('ulcloc_a') in ('paracentral','peripheral') and pe.get('ulcclk_a') in ('1시','2시'))
        chk('크기(각막 대비 %)가 들어감',bool(re.match(r'~\d+% × \d+%',pe.get('ulcpc_a',''))))
        chk('다른 눈(OD)은 비어 있음',not pe.get('eyd_b') and not pe.get('ulcer_b'))
        chk('화면에 그림 도형이 보임',await pg.evaluate("document.querySelectorAll('.eysvg[data-s=\"a\"] .eyp').length===1"))
        # 콕 누르기 = 작은 점
        await pg.evaluate("document.querySelector('.eysvg[data-s=\"b\"]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=\"b\"]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        await pg.mouse.click(box['x']+box['w']*0.5,box['y']+box['h']*0.5);await pg.wait_for_timeout(700)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('콕 누르면 가운데 작은 점(central)',pe.get('ulcloc_b')=='central' and not pe.get('ulcclk_b'))
        # 한 획 취소·지우기
        await pg.evaluate("document.querySelector('[data-act=eyundo][data-s=b]').click()");await pg.wait_for_timeout(600)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('한 획 취소하면 그림·자동 칸이 지워짐',not pe.get('eyd_b') and not pe.get('ulcloc_b'))
        await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').click()");await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('지우기 한 번 누르면 아직 안 지워지고 확인 문구',bool(pe.get('eyd_a')) and '정말 지울까요' in await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').textContent"))
        await pg.evaluate("document.querySelector('[data-act=eyclr][data-s=a]').click()");await pg.wait_for_timeout(600)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('한 번 더 누르면 지워짐',not pe.get('eyd_a') and not pe.get('ulcpc_a'))
        # 너무 복잡한 그림은 거절
        r=await pg.evaluate("(()=>{const p=find('checkup','e1');const big=Array.from({length:40},(_,i)=>Array.from({length:60},(_,j)=>[(i*7+j)%100,(j*3+i)%100]));return eyStr(big).length>EYMAX})()")
        chk('아주 복잡한 그림은 길이 한도를 넘는 것으로 판별',r)
        # 🆕 그린 뒤 상세 팝업
        await pg.evaluate("eyPopClose();['a','b'].forEach(x=>{const q=()=>document.querySelector('[data-act=eyclr][data-s='+x+']');q().click();q().click()})");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('.eysvg[data-s=\"a\"]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(300)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=\"a\"]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        await pg.mouse.click(box['x']+box['w']*0.5,box['y']+box['h']*0.4);await pg.wait_for_timeout(700)
        chk('그리고 나면 상세 팝업이 뜸(왼눈)',await pg.evaluate("!!document.getElementById('eyp')&&S.eyPop.s==='a'"))
        await pg.evaluate("document.querySelector('#eyp [data-act=eyset][data-k=ulcdp][data-v=stromal]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate("(()=>{const i=document.querySelector('#eyp input[data-ek=ulcsz]');i.value='3';i.dispatchEvent(new Event('change',{bubbles:true}))})()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('#eyp [data-act=eyset][data-k=fluo][data-v=\"+\"]').click()");await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('팝업에서 깊이·크기(mm)·형광염색이 칸에 들어감',pe.get('ulcdp_a')=='stromal' and pe.get('ulcsz_a')=='3mm' and pe.get('fluo_a')=='+')
        chk('팝업이 다시 그려져도 값 표시 유지',await pg.evaluate("document.querySelector('#eyp input[data-ek=ulcsz]').value==='3'"))
        chk('팝업에는 전체 지우기 버튼이 없음',await pg.evaluate("!document.querySelector('#eyp [data-act=eyclr]')"))
        await pg.evaluate("document.querySelector('#eyp [data-act=eycancel]').click()");await pg.wait_for_timeout(400)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('팝업 취소: 이번 입력(그림·종류·크기…) 모두 되돌리고 팝업 닫힘',not any(pe.get(k+'_a') for k in ['eyd','ulcer','fluo','ulcloc','ulcpc','ulcsz','ulcdp'])and await pg.evaluate("!document.getElementById('eyp')"))
        print('errors',errs);await b.close()
        print('bad',len(bad))
asyncio.run(main())
