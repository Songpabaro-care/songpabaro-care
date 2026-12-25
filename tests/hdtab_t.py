# 폰 머리·탭 한 줄 + 처치 태블릿 이름 줄 (가짜 Firebase)
#  · 폰(760px 이하): 로고 줄을 낮추고 탭을 아이콘 옆 글자 한 줄로, 카드를 보는 동안은 탭 줄을 숨김(시안 B) → 카드가 더 많이 보임 · 아이패드·PC 탭은 그대로
#  · 환축 케어 맨 위 숫자 칸: 강아지·고양이 대신 ⚠ 지남(누르면 그 환축만) · 📷 사진 찍어 등록 버튼 뺌(🔄 인투링크로 맞추기는 그대로)
#  · 처치 태블릿: 노란 체중 띠 대신 이름 줄의 체중 알약(체중 없으면 빨강), 처치하기/처치표 만들기도 이름 줄로,
#    라운딩·약물 칸과 밥 버튼은 한 줄 → 첫 처치 세트가 위에서 바로 보임 · 폰 처치 창은 그대로
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/hdtab_t.py [--shots]
import json,re,asyncio,time,sys,os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'polish_t.py'),encoding='utf-8').read().split('async def main(')[0])
DB['rooms']['songpa-baro-care']['care_patients']['h3']={"id":"h3","name":"까불이","species":"cat","category":"입원","logs":[],"tasks":[T(9,"경구약 PO (SID)",30,24),T(10,"세파졸린 IV",-90,12)]}
async def tabOpen(pg,pid):
    await pg.evaluate("scrOpen('tab')");await pg.wait_for_timeout(600)
    await pg.evaluate(f"document.querySelector('[data-act=tabsel][data-id={pid}]').click()");await pg.wait_for_timeout(700)
    await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/다시 안 보기/.test(x.textContent));if(b)b.click()})()");await pg.wait_for_timeout(300)
TABS="(()=>{const t=[...document.querySelectorAll('#tabs .tab')];return {tops:[...new Set(t.map(e=>Math.round(e.getBoundingClientRect().top)))],hs:t.map(e=>Math.round(e.getBoundingClientRect().height)),cut:t.filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.trim()),over:document.documentElement.scrollWidth>innerWidth,hd:Math.round(document.querySelector('header').getBoundingClientRect().height)}})()"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':CHROME} if CHROME else {}));errs=[]
        # ── 폰 (안드로이드) ──
        ctx,pg=await page(b,errs,390,844,touch=True,ua=AND)
        await pg.evaluate("try{badge(true)}catch(e){}");await pg.wait_for_timeout(200)  # 연결된 상태(실시간 동기화 중)로 잼
        t=await pg.evaluate(TABS)
        check('폰: 머리 높이 120px 이하 (전 190px · 상단 현황 버튼 뒤 117)', t["hd"]<=120, t['hd'])
        check('폰: 탭 4개가 한 줄 · 손가락 높이 36px 이상', len(t['tops'])==1 and min(t['hs'])>=36 and max(t['hs'])<=44, t)
        check('폰 390px: 탭 글자 안 잘림 · 옆으로 안 넘침', not t['cut'] and not t['over'], t['cut'])
        # 맨 위 숫자 칸: 강아지·고양이 대신 ⚠ 지남 · 📷 사진 찍어 등록 버튼 뺌 (🔄 인투링크로 맞추기는 그대로)
        r=await pg.evaluate("(()=>{const S2=[...document.querySelectorAll('#dash .stat')];const L=S2.find(b=>b.dataset.k==='LATE');return [S2.map(b=>b.querySelector('small').innerText),L?[L.querySelector('b').innerText,L.classList.contains('late')]:null,[...document.querySelectorAll('#dash .pill')].map(b=>b.innerText.trim())]})()")
        check('숫자 칸: 전체·입원·호텔·외래·⚠ 지남 (강아지·고양이 뺌) · 지남 1마리는 빨강', r[0]==['전체','입원','호텔','외래','⚠ 지남'] and r[1]==['1',True], r[:2])
        check('📷 사진 찍어 등록 버튼 뺌 · 🔄 인투링크로 맞추기는 그대로', not any('사진' in x for x in r[2]) and any('인투링크로 맞추기' in x for x in r[2]), r[2])
        await pg.click('#dash .stat[data-k=LATE]');await pg.wait_for_timeout(400)
        r=await pg.evaluate("[[...document.querySelectorAll('#list .tile')].map(t=>t.dataset.id),document.querySelector('#dash .stat[data-k=LATE]').classList.contains('on')]")
        check('⚠ 지남을 누르면 늦은 처치가 있는 환축만 (까불이)', r[0]==['h3'] and r[1], r)
        await pg.click('#dash .stat[data-k=LATE]');await pg.wait_for_timeout(400)
        check('한 번 더 누르면 전체로', await pg.evaluate("document.querySelectorAll('#list .tile').length")==3)
        await pg.evaluate("document.querySelector('.tile[data-id=h1]').click()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("(()=>{const b=document.querySelector('.backbar').getBoundingClientRect(),f=document.querySelector('.row.stk');return [getComputedStyle(document.getElementById('tabs')).display,Math.round((f?f.getBoundingClientRect().top:innerHeight)-b.bottom)]})()")
        check('폰: 카드를 보는 동안은 탭 줄 숨김 (시안 B)', r[0]=='none', r)
        check('폰 390×844: 카드가 보이는 높이 630px 이상 (전 512px)', r[1]>=630, r)
        if SHOTS: await pg.screenshot(path='/tmp/hdtab_phone.png')
        for _ in range(4):
            await pg.mouse.wheel(0,300);await pg.wait_for_timeout(500)
        await pg.evaluate("render()");await pg.wait_for_timeout(400)
        g=await pg.evaluate("(()=>{const h=document.querySelector('header').getBoundingClientRect(),b=document.querySelector('.backbar').getBoundingClientRect();return [Math.round(b.top-h.bottom),Math.round(scrollY)]})()")
        check('폰 카드: 내려 보다 새로 그려도 "← 목록으로" 줄이 머리 밑에 붙음', abs(g[0])<=2 and g[1]>300, g)
        await pg.click('.backbar .backb');await pg.wait_for_timeout(500)
        check('"← 목록으로" 누르면 탭 줄이 다시 보임', await pg.evaluate("getComputedStyle(document.getElementById('tabs')).display!=='none'&&!document.querySelector('.backbar')"))
        await pg.set_viewport_size({'width':360,'height':740});await pg.wait_for_timeout(400)
        t=await pg.evaluate(TABS)
        check('폰 360px: 탭 한 줄 · 글자 안 잘림 · 옆으로 안 넘침', len(t['tops'])==1 and not t['cut'] and not t['over'], t)
        # 폰 처치 창(태블릿 아님)은 그대로: 큰 처치하기/처치표 탭 · 이름 옆 체중 칩
        await pg.evaluate("document.querySelector('[data-act=tkopen][data-id=h1]').click()");await pg.wait_for_timeout(600)
        r=await pg.evaluate("[document.body.classList.contains('tkdock'),!!document.querySelector('#tk .seg2:not(.tkseg):not(.sm) [data-v=plan]'),!!document.querySelector('#tk .tkhn .sxb'),!!document.querySelector('#tk .bwpill'),!!document.querySelector('#tk .tkline')]")
        check('폰 처치 창은 그대로 (큰 탭 · 체중 칩 · 알약 없음)', r==[False,True,True,False,False], r)
        await ctx.close()
        # ── 아이패드 세로: 탭은 그대로(아이콘 위 · 글자 아래) ──
        ctx,pg=await page(b,errs,820,1180,touch=True,ua=IPAD)
        t=await pg.evaluate(TABS)
        check('아이패드: 탭 모양 그대로 (높이 50px 넘음)', min(t['hs'])>50, t['hs'])
        await ctx.close()
        # ── 처치 태블릿 (가로) ──
        ctx,pg=await page(b,errs,1180,820,touch=True)
        await tabOpen(pg,'h1')
        r=await pg.evaluate("(()=>{const p=document.querySelector('#tk .tkrow .bwpill');return [!!document.querySelector('#tk .bwchk'),p?p.innerText.replace(/\\s+/g,' '):'',p?p.title:'']})()")
        check('태블릿: 노란 띠 대신 이름 줄 체중 알약 "⚖ 3.42kg 체중 다름"', not r[0] and '3.42kg' in r[1] and '체중 다름' in r[1] and '처치 전에 체중 확인' in r[2], r)
        sg=await pg.evaluate("[...document.querySelectorAll('#tk .tkrow .tkseg button')].map(b=>b.innerText+(b.classList.contains('on')?'*':''))")
        check('태블릿: 처치하기·처치표 만들기는 이름 줄 (처치표 만들기가 먼저 켜짐)', len(sg)==2 and sg[1].endswith('*') and '처치하기' in sg[0] and '처치표 만들기' in sg[1], sg)
        await pg.evaluate("document.querySelector('#tk .tkseg [data-v=do]').click()");await pg.wait_for_timeout(400)
        r=await pg.evaluate("(()=>{const s=document.querySelector('#tk .tset'),a=document.querySelector('#tk .tkline>.seg2.sm'),h=document.querySelector('#tk .tkline>.hbar');return [s?Math.round(s.getBoundingClientRect().top):null,a&&h?Math.abs(a.getBoundingClientRect().top+a.offsetHeight/2-(h.getBoundingClientRect().top+h.offsetHeight/2))<4:null,Math.round(document.querySelector('#tk .tkhd').offsetHeight)]})()")
        check('태블릿: 첫 처치 세트가 230px 위에서 시작 (전 330px)', r[0] is not None and r[0]<230, r)
        check('태블릿: 라운딩·약물 칸과 밥 버튼이 한 줄', r[1] is not False, r)
        if SHOTS: await pg.screenshot(path='/tmp/hdtab_tab.png')
        await pg.click('#tk .tkseg [data-v=plan]');await pg.wait_for_timeout(500)
        r=await pg.evaluate("[(document.querySelector('#tk .tkseg .on')||{}).innerText||'',!!document.querySelector('#tk .shw .sht'),!!document.querySelector('#tk .tset')]")
        check('태블릿: 처치표 만들기 한 번에 (켜짐 표시 · 시간표 한 화면)', '처치표 만들기' in r[0] and r[1] and not r[2], r)
        await pg.click('#tk .tkseg [data-v=do]');await pg.wait_for_timeout(500)
        check('태블릿: 처치하기로 돌아옴', await pg.evaluate("!!document.querySelector('#tk .tset')&&/처치하기/.test((document.querySelector('#tk .tkseg .on')||{}).innerText||'')"))
        await pg.click('#tk .bwpill .bwdf');await pg.wait_for_timeout(400)
        check('태블릿: 알약의 "체중 다름" → 체중 고치기 창', await pg.evaluate("(()=>{const m=document.getElementById('wpM');return !!m&&m.classList.contains('open')&&!!document.getElementById('bwIn')})()"))
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))");await pg.wait_for_timeout(200)
        await pg.evaluate("document.querySelector('[data-act=tabsel][data-id=h3]').click()");await pg.wait_for_timeout(600)
        r=await pg.evaluate("(()=>{const p=document.querySelector('#tk .tkrow .bwpill');return p?[p.className,p.innerText.replace(/\\s+/g,' ')]:null})()")
        check('태블릿: 체중 없으면 빨간 "⚖ 체중 없음 + 체중 넣기"', r and 'no' in r[0].split() and '체중 없음' in r[1] and '체중 넣기' in r[1], r)
        await ctx.close()
        # ── 처치 태블릿 (아이패드 세로): 넘치지 않음 ──
        ctx,pg=await page(b,errs,820,1180,touch=True,ua=IPAD)
        await tabOpen(pg,'h1')
        await pg.evaluate("document.querySelector('#tk .tkseg [data-v=do]').click()");await pg.wait_for_timeout(400)
        r=await pg.evaluate("(()=>{const hd=document.querySelector('#tk .tkhd'),bad=[...hd.querySelectorAll('*')].filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).overflowX==='visible').map(e=>e.className||e.tagName),s=document.querySelector('#tk .tset');return [bad.slice(0,4),s?Math.round(s.getBoundingClientRect().top):null]})()")
        check('아이패드 세로 처치 태블릿: 머리 안 넘침 · 첫 세트 300px 위', not r[0] and r[1] is not None and r[1]<300, r)
        await ctx.close()
        # ── 어두운 화면 ──
        ctx,pg=await page(b,errs,1180,820,touch=True,dark=True)
        await tabOpen(pg,'h1')
        bg=await pg.evaluate("getComputedStyle(document.querySelector('#tk .bwpill')).backgroundColor")
        lum=sum(int(x) for x in re.findall(r'\d+',bg)[:3])/3
        check('어두운 화면: 체중 알약도 어두움', lum<90, bg)
        await ctx.close()
        check('화면 오류 없음', not errs, errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED')
asyncio.run(main())
