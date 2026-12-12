# 🧫 요검사 새 결과 알림: 처음 켤 때는 알림 없음 · 새 결과가 오면 알림·'새 결과' 표시 · 요검사 탭을 열면 표시 사라짐 · 다른 환축·오래된 결과는 알림 없음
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
        ctx=await b.new_context(viewport={'width':1180,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.code='uatest';S.p.checkup=[{id:'u1',name:'소변이',chartNo:'41',species:'dog',category:'검진'},{id:'u2',name:'다른아이',chartNo:'42',species:'cat',category:'검진'}];S.live={checkup:true};S.cached={};
          window.__toasts=[];const o=window.toast;window.toast=function(m,a){window.__toasts.push(m);return o&&o.apply(this,arguments)};
          const g=document.getElementById('gate');if(g)g.classList.remove('open');
          ST.labv={v:{'41':{URINE:{t:Date.now()-3600000,u:'fluidlab #1 · 2026-12-12 09:00',items:{USG:'1.030','U-RBC':'3 /µL'}}}},got:true}}""")
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(300)
        # 1) 처음 켤 때(기록 없음): 이미 있던 결과는 알림 없이 '본 것'으로
        await pg.evaluate("uaWatch()");await pg.wait_for_timeout(300)
        chk('처음에는 알림 없음',await pg.evaluate("window.__toasts.length===0"))
        chk('이미 있던 결과는 새 결과가 아님',await pg.evaluate("!uaNewOf(S.p.checkup[0])"))
        # 2) 새 결과 도착
        await pg.evaluate("ST.labv.v['41']['URINE@2']={t:Date.now(),u:'fluidlab #1 · 2026-12-12 10:00',items:{USG:'1.040','U-WBC':'9 /µL'}};uaWatch()");await pg.wait_for_timeout(300)
        chk('새 결과 알림이 뜸(환축 이름 포함)',await pg.evaluate("window.__toasts.some(m=>m.includes('소변이')&&m.includes('요검사'))"))
        chk('새 결과 표시가 켜짐',await pg.evaluate("uaNewOf(S.p.checkup[0])"))
        chk('다른 환축은 영향 없음',await pg.evaluate("!uaNewOf(S.p.checkup[1])"))
        await pg.evaluate("window.__toasts.length=0;uaWatch()");await pg.wait_for_timeout(200)
        chk('같은 결과로 알림이 또 뜨지 않음',await pg.evaluate("window.__toasts.length===0"))
        # 3) 화면 표시: 요검사 탭에 '새 결과'
        await pg.evaluate("S.sel.checkup='u1';S.oCat='PE';S.pqOpen=null;find('checkup','u1').pq=['PE','Abd/UG'];render()");await pg.wait_for_timeout(500)
        txt=await pg.evaluate("[...document.querySelectorAll('.otab')].map(x=>x.textContent).join('|')")
        print('  탭:',txt[:160])
        # 4) 요검사 탭 열면 표시 사라짐
        await pg.evaluate("find('checkup','u1').pq=['PE','Urinalysis'];render()");await pg.wait_for_timeout(400)
        has=await pg.evaluate("[...document.querySelectorAll('.otab')].some(x=>/Urinalysis/.test(x.textContent)&&/새 결과/.test(x.textContent))")
        chk('요검사 탭에 새 결과 표시',has)
        await pg.evaluate("document.querySelector('.otab[data-c=Urinalysis]').click()");await pg.wait_for_timeout(500)
        chk('탭을 열면 새 결과 표시가 사라짐',await pg.evaluate("!uaNewOf(S.p.checkup[0])"))
        chk('다시 열어도(새로고침 뒤에도) 본 것으로 기억(localStorage)',await pg.evaluate("(JSON.parse(localStorage.getItem('uaSeen:uatest'))||{})['41']>0"))
        # 5) 오래된 결과(48시간 지남)·번호 없는 환축은 알림 없음
        await pg.evaluate("window.__toasts.length=0;ST.labv.v['41']['URINE@3']={t:Date.now()-50*3600000,u:'fluidlab',items:{USG:'1.020'}};ST.labv.v['99']={URINE:{t:Date.now(),u:'fluidlab',items:{USG:'1.020'}}};uaWatch()");await pg.wait_for_timeout(300)
        chk('오래된 결과·목록에 없는 번호는 알림 없음',await pg.evaluate("window.__toasts.length===0"))
        # 6) 또 새 결과가 오면 요검사 탭을 보고 있는 중이라 알림 없이 바로 본 것으로
        await pg.evaluate("window.__toasts.length=0;ST.labv.v['41']['URINE@4']={t:Date.now()+1000,u:'fluidlab #1 · 2026-12-12 11:00',items:{USG:'1.050'}};uaWatch()");await pg.wait_for_timeout(300)
        chk('요검사 탭을 보고 있으면 알림 없이 바로 본 것',await pg.evaluate("window.__toasts.length===0&&!uaNewOf(S.p.checkup[0])"))
        print('errors',errs,'bad',len(bad));await b.close()
asyncio.run(main())
