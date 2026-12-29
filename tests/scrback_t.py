# 🧪 '오더 화면으로'(할 처치로 등) 버튼이 다른 버튼·검색칸을 가리지 않는지: 차트 복사 보드, 건강검진 전체 폭, 좁은 태블릿, 폰(머리를 접었을 때 포함) (가짜 Firebase)
import asyncio,re
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
OV="""()=>{const b=document.getElementById('scrBack'),r=b.getBoundingClientRect();if(!r.width)return 'hidden';const hit=[];document.querySelectorAll('button,input,select,label,b,a,.meta,h1').forEach(e=>{if(b.contains(e)||e.contains(b)||e.closest('#fchat'))return;const q=e.getBoundingClientRect();if(!q.width||getComputedStyle(e).visibility=='hidden')return;const x=Math.min(r.right,q.right)-Math.max(r.left,q.left),y=Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top);if(x>1&&y>1){const cx=Math.max(r.left,q.left)+x/2,cy=Math.max(r.top,q.top)+y/2,st=document.elementsFromPoint(cx,cy);if(st.includes(e))hit.push((e.id||e.dataset.act||e.className||e.tagName)+':'+(e.textContent||e.placeholder||'').trim().slice(0,14))}});return [Math.round(r.left),Math.round(r.top),Math.round(r.right),hit]}"""
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f' ← {x}'))
    if not c: errs.append(n)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{f"h{i}":{"id":f"h{i}","name":"구름","species":"cat","category":"입원","chartNo":str(8985+i),"logs":[]} for i in range(12)}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def one(sc,W,H):
            pg=await (await b.new_context(viewport={'width':W,'height':H})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
            await pg.goto('file:///home/claude/songpabaro-care/index.html?screen='+sc,wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
            await pg.evaluate("()=>{if(Q.view)scrClose()}");await pg.wait_for_timeout(300);T=f'{sc} {W}px '
            x=await pg.evaluate(OV);ck(T+'목록 화면',x!='hidden' and not x[3],x)
            if W<761:
                await pg.evaluate("()=>document.body.classList.add('hdmin')");ck(T+'머리가 접히면 버튼도 숨어 탭을 안 가림',await pg.evaluate(OV)=='hidden')
            if W>=1000:
                await pg.evaluate("()=>{pcOpen();pcPick('h1')}");await pg.wait_for_timeout(300);x=await pg.evaluate(OV);ck(T+'차트 복사 보드 · 검색칸과 닫기',x!='hidden' and not x[3],x)
                y=await pg.evaluate("()=>[document.querySelector('#pcb [data-act=pcclose]').getBoundingClientRect().right,innerWidth]");ck(T+'닫기 버튼이 화면 안에 있음',y[0]<=y[1],y)
                await pg.evaluate("()=>[...document.querySelectorAll('#tabs button')].find(e=>e.textContent.includes('건강검진')).click()");await pg.wait_for_timeout(300)
                x=await pg.evaluate(OV);ck(T+'건강검진 전체 폭',await pg.evaluate("()=>document.body.classList.contains('ckfull')") and x!='hidden' and not x[3],x)
            await pg.close()
        await asyncio.gather(*[one(*a) for a in (('lab',1920,1050),('nurse',1300,850),('lab',1024,768),('tx',820,1100),('chat',390,800))])
        await b.close()
    print('errors',errs)
asyncio.run(main())
