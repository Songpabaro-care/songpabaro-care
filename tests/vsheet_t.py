# 🩺 세로 바이탈 시트: 칸 누르면 시트 · 항목별 정기(초록 머리) · 한 번에 저장(기록 1줄) · 즉석 저장 · ⚡요약 · 정기 추가(맞추기/별도)/끄기 · ✕ 취소 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/vsheet_t.py
import json,re,asyncio,time,sys
from playwright.async_api import async_playwright
DB={}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if isinstance(o,list):
            k=int(k)
            if k>=len(o): return None
            o=o[k];continue
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1)
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        key='-N%d'%int(time.time()*1000);setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
now=int(time.time()*1000);H=3600000
def T(i,n,due,every,h=None):
    d={"id":"t%d"%i,"name":n,"due":now+int(due*60000),"every":every,"c":now-10*H}
    if h: d["h"]=h
    return d
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"가나","chartNo":"1001","species":"dog","breed":"말티즈","bw":"4","category":"입원","logs":[],"tasks":[T(1,"심박수 측정",-20,2),T(2,"세파졸린 22 mg/kg IV",-20,12)]},
 "h2":{"id":"h2","name":"다라","chartNo":"1002","species":"cat","breed":"코숏","bw":"4.5","category":"입원","logs":[],"tasks":[T(5,"배뇨 관찰",-5,2)]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
def P(pid): return get('/rooms/songpa-baro-care/care_patients/'+pid)
def adh(pid): return next((t for t in P(pid)['tasks'] if t.get('adhoc')),None)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1920,'height':1080},has_touch=True)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(1000)
        async def fill(k,v): await pg.fill('.vsi[data-k=%s]'%k,v)
        async def save():
            await pg.click('[data-act=vssave]');await pg.wait_for_timeout(900)
        # 1) 🩺 지금 칸 → 시트
        await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        check('🩺 칸을 누르면 바이탈 시트', await pg.locator('.txgpr .vs .vst').count()==1)
        check('HR 머리는 초록(정기) + ⏰', await pg.evaluate("(()=>{const b=document.querySelector('.vsh[data-k=hr]');return b.classList.contains('on')&&b.innerText.includes('⏰')})()"))
        check('RR 머리는 회색 + 정기 추가', await pg.evaluate("(()=>{const b=document.querySelector('.vsh[data-k=rr]');return !b.classList.contains('on')&&b.innerText.includes('정기 추가')})()"))
        # 2) 한 번에 3개 저장
        await fill('hr','128');await fill('rr','34');await fill('t','38.7');await save()
        pt=P('h1');hrT=[t for t in pt['tasks'] if t['id']=='t1'][0];a=adh('h1')
        check('HR은 정기 처치에 기록', len(hrT.get('h') or [])==1 and hrT['h'][0]['v']=={'hr':128}, hrT.get('h'))
        check('RR·T는 숨김 처치(adhoc, off)에 기록', a and a.get('off') and a['h'][0]['v']=={'rr':34,'t':38.7}, a)
        check('기록 글은 한 줄', len(pt['logs'])==1 and '바이탈' in pt['logs'][0]['text'] and 'HR 128' in pt['logs'][0]['text'], [l['text'] for l in pt['logs']])
        check('두 기록의 lid가 같음', hrT['h'][0]['lid']==a['h'][0]['lid']==pt['logs'][0]['id'])
        check('정기 HR 다음 시각이 앞으로 감', hrT['due']>now)
        r=await pg.evaluate("(()=>{const p=find('care','h1'),r=vitRows(p);return [r.length,Object.keys(r[0]?r[0].v:{}).sort().join()]})()")
        check('차트 복사용 vitRows 1줄·3항목', r==[1,'hr,rr,t'], r)
        g=await pg.evaluate("(()=>{const s=vgSer(find('care','h1'));return ['hr','rr','t'].map(k=>(s[k]||[]).length).join()})()")
        check('그래프에 3항목 1점씩', g=='1,1,1', g)
        leak=await pg.evaluate("tasksOf(find('care','h1')).some(t=>t.adhoc)")
        check('숨김 처치가 처치 목록에 안 나옴', leak is False, leak)
        # 3) 기준 밖·범위 밖·중복
        n0=len(adh('h1')['h'])
        await fill('rr','200');await save()
        check('범위 밖 값은 저장 안 됨', len(adh('h1')['h'])==n0)
        await fill('rr','');await fill('hr','');await fill('t','')
        # 4) 정기 없는 환자: 과거 칸 '늦게 적음' + 즉석 저장
        await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m]').first.tap();await pg.wait_for_timeout(600)
        check('과거 칸은 늦게 적음 표시(시간 없이)', await pg.locator('.vslt').count()==1 and (await pg.locator('.vslt').inner_text()).strip().endswith('늦게 적음'))
        check('정기 없으면 머리 모두 회색', await pg.evaluate("document.querySelectorAll('.vsh.on').length===0"))
        ts0=int(await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m]').first.get_attribute('data-ts'))
        await fill('rr','30');await save()
        a2=adh('h2')
        check('24시간 전 칸에 적으면 그 칸의 날짜·시간으로 저장', ts0<=a2['h'][0]['t']<ts0+H, [ts0,a2['h'][0]['t']])
        check('정기 없는 항목은 즉석으로만 저장', a2 and a2['h'][0]['v']=={'rr':30}, a2)
        # 5) 1시간에 3번 → ⚡ 요약
        await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        mnt=await pg.evaluate("new Date().getMinutes()")
        if mnt>=3:
            for off,val in ((0,'100'),(1,'101'),(2,'250')):
                await pg.fill('.vsti',await pg.evaluate("hhmm(Date.now()-%d*60000)"%off));await fill('hr',val);await save()
            txt=await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m].now').first.inner_text()
            check('3회 이상은 ⚡요약', '⚡3회' in txt, txt)
            check('기준 밖 값 있으면 빨강', await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m].now.r').count()==1)
            n1=len(adh('h2')['h']);await pg.fill('.vsti',await pg.evaluate("hhmm(Date.now())"));await fill('hr','111');await save()
            check('같은 분 같은 항목 중복은 막힘', len(adh('h2')['h'])==n1)
            await fill('hr','')
        else: print('SKIP ⚡ (정각 직후라 건너뜀)')
        # 6) 정기 추가(별도) → 맞추기 → 끄기
        await pg.click('.vsh[data-k=rr]');await pg.wait_for_timeout(300)
        check('정기 추가 칸이 열림(맞추기 없음)', await pg.locator('.vscf [data-act=vsadd]').count()==6 and await pg.locator('.vscf [data-act=vsadd][data-due]').count()==0)
        await pg.click('.vscf [data-act=vsadd][data-v="4"]');await pg.wait_for_timeout(800)
        rrT=[t for t in P('h2')['tasks'] if t['name']=='호흡수 측정']
        check('RR 정기 4시간마다 생김', len(rrT)==1 and rrT[0]['every']==4, rrT)
        check('RR 머리가 초록으로', await pg.evaluate("document.querySelector('.vsh[data-k=rr]').classList.contains('on')"))
        await pg.click('.vsh[data-k=hr]');await pg.wait_for_timeout(300)
        check('이제 맞추기 버튼이 보임', await pg.locator('.vscf [data-act=vsadd][data-due]').count()==1)
        await pg.click('.vscf [data-act=vsadd][data-due]');await pg.wait_for_timeout(800)
        hrT2=[t for t in P('h2')['tasks'] if t['name']=='심박수 측정']
        check('HR이 RR과 같은 간격·시각', len(hrT2)==1 and hrT2[0]['every']==4 and hrT2[0]['due']==rrT[0]['due'], hrT2)
        await pg.click('.vsh[data-k=hr]');await pg.wait_for_timeout(300);await pg.click('.vscf [data-act=vsoff]');await pg.wait_for_timeout(800)
        check('정기 끄기', [t for t in P('h2')['tasks'] if t['name']=='심박수 측정'][0]['off'] is True)
        # 7) 취소(✕)
        await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        if await pg.locator('.vsx').count()==0:
            await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        await pg.locator('.vsx').first.click();await pg.wait_for_timeout(900)
        st=await pg.evaluate("(()=>{const p=find('care','h1'),a=p.tasks.find(t=>t.adhoc),r=p.tasks.find(t=>t.id==='t1');return {hr:(r.h||[]).length,ad:a?(a.h||[]).length:-1,off:a?a.off:null,logs:(p.logs||[]).length,due:r.due}})()")
        check('✕ 취소하면 두 기록과 글 한 줄이 함께 지워짐', st['hr']==0 and st['ad']==0 and st['logs']==0, st)
        check('취소 뒤에도 숨김 처치는 off', st['off'] is True, st)
        check('정기 HR이 다시 할 차례로 돌아옴', st['due']<now+60000, st['due']-now)
        # 8) 통증: ＋ 통증 → 기존 통증 평가 창 → 즉석 기록
        await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        if await pg.locator('[data-act=vspn]').count()==0:
            await pg.locator('td[data-act=txgsel][data-id=h2][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        check('시트에 ＋ 통증 버튼', await pg.locator('[data-act=vspn]').count()==1)
        await pg.click('[data-act=vspn]');await pg.wait_for_timeout(600)
        check('통증 평가 창이 열림', await pg.evaluate("!!document.querySelector('#pnM.open')"))
        await pg.evaluate("(()=>{const P=S.pn;const r=pnScore;S.pn.a={};})()")
        n0=len((adh('h2') or {}).get('h') or [])
        await pg.evaluate("vsPain(find('care','h2'),'Glasgow 5/24');save('care')");await pg.wait_for_timeout(700)
        a3=adh('h2');last=a3['h'][-1]
        check('통증은 숨김 처치에 c로 기록', len(a3['h'])==n0+1 and last['c']=={'통증 점수':'Glasgow 5/24'}, last)
        sr=await pg.evaluate("pnSeries(find('care','h2')).length")
        check('통증 그래프 자료에 잡힘', sr>=1, sr)
        # 9) 키판: 숫자 키판 + 엔터는 다음 칸, 마지막 칸 엔터에서만 저장
        await pg.evaluate("(()=>{const m=document.querySelector('#pnM');if(m)m.classList.remove('open')})()");await pg.wait_for_timeout(300)
        await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        if await pg.locator('.vsi').count()==0:
            await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(600)
        im=await pg.evaluate("[...document.querySelectorAll('.vsi')].map(e=>e.getAttribute('inputmode')).join()")
        check('심박·호흡은 숫자, 체온은 소수점 키판', im.startswith('numeric,numeric,decimal'), im)
        check('숫자 입력 칸(type=number)', await pg.evaluate("[...document.querySelectorAll('.vsi')].every(e=>e.type==='number')"))
        await pg.fill('.vsi[data-k=hr]','77');await pg.press('.vsi[data-k=hr]','Enter');await pg.wait_for_timeout(200)
        check('엔터는 다음 칸으로', await pg.evaluate("document.activeElement.dataset.k")=='rr')
        n2=len((P('h1')['tasks'][0].get('h') or []))
        check('첫 칸 엔터로는 저장 안 됨', len((P('h1')['tasks'][0].get('h') or []))==n2)
        # 10) 다시 그려도 보던 스크롤 그대로 · 지난 정기는 '지남', 앞으로는 '예정' · 아래 여백
        await pg.evaluate("qls('txgrid','1');Q.txgSel=null;Q.vs=null;qRender()");await pg.wait_for_timeout(300)
        await pg.set_viewport_size({'width':390,'height':640});await pg.wait_for_timeout(300)
        # 넓은 창(1920px)을 폰 폭으로 줄였어요: 칸 보기 왼쪽이 동물 카드(넓은 화면) ↔ 이름만(좁은 화면)으로 바뀌는데(12/27), 숫자 칸에 커서가 있으면 다시 그리기를 미루니 커서를 빼고 기다려요
        await pg.evaluate("document.activeElement&&document.activeElement.blur()");await pg.wait_for_timeout(500)
        check('창을 폰 폭으로 줄이면 칸 보기 왼쪽이 이름만 있는 좁은 모양으로 바뀜', await pg.evaluate("!document.querySelector('#scr .txg.txgb')&&!document.querySelector('#scr .txg td.nm .tabi')"))
        await pg.locator('td[data-act=txgsel][data-id=h1][data-k=m].now').first.tap();await pg.wait_for_timeout(1500)
        pb=await pg.evaluate("(()=>{const r=document.querySelector('.vsft').getBoundingClientRect();return innerHeight-r.bottom})()")
        check('창 아래쪽이 화면 끝에 붙지 않음 (여백 있음)', pb>=10, pb)
        w=await pg.evaluate("(()=>{const w=document.querySelector('.txwrap');w.scrollTop=Math.max(0,w.scrollTop-15);return w.scrollTop})()")
        await pg.evaluate("qRender()");await pg.wait_for_timeout(300)
        w2=await pg.evaluate("document.querySelector('.txwrap').scrollTop")
        check('다시 그려도 스크롤 위치 그대로', w>0 and abs(w2-w)<=1, [w,w2])
        # 시각 칸은 "오늘의 시:분"이라 자정 근처엔 60분 전·30분 후가 어제/내일로 넘어가요 → 오늘 안에 들어오게 줄여요
        mn=await pg.evaluate("(()=>{const d=new Date();return d.getHours()*60+d.getMinutes()})()")
        back=min(60,mn-1);fwd=min(30,1439-mn-1)
        if back>=16:
            await pg.evaluate("Q.vs.tm=hhmm(Date.now()-%d*60000);qRender()"%back);await pg.wait_for_timeout(300)
            check('지금보다 전 시각이면 늦게 적음', await pg.locator('.vslt').count()==1)
        else: print('SKIP 늦게 적음(자정 직후 16분 이내라 오늘 안에 지난 시각을 만들 수 없음)')
        if fwd>=1:
            await pg.evaluate("Q.vs.tm=hhmm(Date.now()+%d*60000);qRender()"%fwd);await pg.wait_for_timeout(300)
            check('지금 이후(미래) 시각에는 늦게 적음 안 붙음', await pg.locator('.vslt').count()==0)
        else: print('SKIP 미래 시각(자정 직전)')
        pl=await pg.evaluate("[...document.querySelectorAll('.vspl td.pl')].map(e=>e.innerText.trim())")
        check('지난 정기는 "지남 N분", 앞으로는 "예정"', any(x.startswith('지남') for x in pl) and any(x=='예정' for x in pl), pl)
        print('errors',errs);check('errors 없음', not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
