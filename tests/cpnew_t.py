# 📋 차트로 옮길 때 빠지거나 겹치는 기록이 없는지: 늦게 완료한 처치 · 어제 남은 기록 · 늦게 올라온 기록 · 시계가 다른 기기 · 복사 실패 · 폰 복사 · 보드 SOAP 복사 보관 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/cpnew_t.py
import json,re,asyncio,time
from playwright.async_api import async_playwright
DB={};WR=[]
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
    for k in ks[:-1]: o=o[int(k)] if isinstance(o,list) else o.setdefault(k,{})
    if isinstance(o,list):
        i=int(ks[-1]);o.extend([None]*(i+1-len(o)));o[i]={**(o[i] or {}),**v} if patch else v
    elif v is None: o.pop(ks[-1],None)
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
    WR.append((r.method,path));body=r.post_data;v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
now=int(time.time()*1000);H=3600000
ROOM='songpa-baro-care'
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실 PC","ok":True}},"rooms":{ROOM:{
 "care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"1111","species":"dog","bw":"3.4","category":"입원","logs":[{"id":"l%d"%(now-60*H),"time":"01:00","d":"2020-01-01","text":"처음 기록"}]}},
 "checkup_patients":{"c1":{"id":"c1","name":"보리","chartNo":"2222","species":"dog","bw":"5","pe":{"wt":"5","bcs":"5/9","ment":"BAR"},"soap":{"s":"","o":"","a":"MMVD ACVIM stage B2","p":"Recheck in 1 month"}}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
STUB="window.__cp=[];window.__cf=false;navigator.clipboard.writeText=t=>{if(window.__cf)return Promise.reject(new Error('막힘'));window.__cp.push(t);return Promise.resolve()};document.execCommand=()=>false;1"
NEW="(()=>careRows(find('care','h1'),'new').map(l=>l.text))()"
ADD="([tx,ms,d])=>{const p=find('care','h1'),t=Date.now()+ms;p.logs.unshift({id:'l'+t+Math.random().toString(36).slice(2,4),time:hhmm(t),d:d||dStr(new Date(t)),at:t,text:tx});return p.logs[0].id}"
async def page(b,errs,**k):
    ctx=await b.new_context(**k);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.route(re.compile(r'^https://'),handle);await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500);await pg.evaluate(STUB);return pg
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await page(b,errs,viewport={'width':1400,'height':1000})
        # 1) 보드를 처음 열면 검진 환축이 아니라 입원 환축이 골라짐
        await pg.evaluate("S.live={};S.p.care=[];S.pcCk=[{id:'c1',name:'보리',chartNo:'2222',species:'dog'}];S.pcSel=null;S.pc=true;document.querySelector('#pcb').classList.add('open');pcRender()")
        s0=await pg.evaluate("S.pcSel");await pg.evaluate("ingest('care',ST[PATHS.care].v,true);pcRender()");s1=await pg.evaluate("S.pcSel")
        check('입원 목록을 받기 전엔 고르지 않고, 받으면 입원 환축을 고름',s0 is None and s1=='h1',(s0,s1))
        # 2) 처치 창 '새로 한 처치': 늦게 기록한 이른 시각 처치가 빠지지 않고, 이미 복사한 것이 겹치지 않음
        DN="([n,tm])=>{const p=find('care','h1'),t=Date.now();p.logs.unshift({id:'l'+t+n,time:tm,d:todayStr(),at:t,text:'✓ '+n+' · 처치: 김간호'})}"
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));tkOpen('h1')")
        for n,tm in (('약나','10:00'),('약다','11:00')): await pg.evaluate(DN,[n,tm]);await pg.wait_for_timeout(20)
        CP="v=>{const b=document.createElement('button');b.dataset.act='tkcopy';b.dataset.id='h1';b.dataset.v=v;document.body.appendChild(b);b.click();b.remove()}"
        await pg.evaluate(CP,'new');await pg.wait_for_timeout(300);a=await pg.evaluate("window.__cp.pop()")
        await pg.evaluate(DN,['약가','09:00']);await pg.wait_for_timeout(50);await pg.evaluate(CP,'new');await pg.wait_for_timeout(300);c=await pg.evaluate("window.__cp.pop()")
        check('처치 창: 먼저 나·다 복사',a and '약나' in a and '약다' in a,a)
        check('처치 창: 늦게 기록한 약가만 복사됨 (빠짐·겹침 없음)',c and '약가' in c and '약나' not in c and '약다' not in c,c)
        await pg.evaluate("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));const p=find('care','h1');p.logs=p.logs.slice(-1);['cpAt','cpV','cpN','cpK','vret'].forEach(k=>delete p[k]);1")
        # 3) '오늘 기록'만 복사해도 어제 밤에 남은 기록은 새 기록에 그대로
        yd=await pg.evaluate("dStr(new Date(dayS(Date.now())-36e5))")
        await pg.evaluate("([d])=>{const p=find('care','h1'),t=dayS(Date.now())-36e5;p.cpAt=t-36e5;p.logs.unshift({id:'l'+t+'yy',time:hhmm(t),d,at:t,text:'어제 밤 기록'})}",[yd])
        await pg.evaluate(ADD,['오늘 아침 기록',await pg.evaluate("Math.max(dayS(Date.now())+1000-Date.now(),-60000)"),None])
        r=await pg.evaluate("copyCare(find('care','h1'),'today')");n=await pg.evaluate(NEW);t=await pg.evaluate("window.__cp.pop()");tx=await pg.evaluate("document.querySelector('#toast').textContent")
        check('오늘 기록만 복사: 오늘 것만 들어감',r and '오늘 아침 기록' in t and '어제 밤 기록' not in t)
        check('오늘 기록을 복사해도 어제 남은 기록은 새 기록에 남음 · 안내도 뜸',n==['어제 밤 기록'] and '1건' in tx and '남겨' in tx,(n,tx))
        await pg.evaluate("copyCare(find('care','h1'),'new')");n=await pg.evaluate(NEW);t=await pg.evaluate("window.__cp.pop()")
        check('이어서 새 기록 복사: 어제 것이 나오고 0건이 됨',n==[] and '어제 밤 기록' in t and '오늘 아침 기록' not in t,n)
        # 4) 늦게 올라온 기록·시계가 느린 기기의 기록 (복사 시각보다 앞선 시각)
        await pg.evaluate(ADD,['호흡수 28 (와이파이 끊겼던 폰)',-20*60000,None]);n=await pg.evaluate(NEW)
        check('복사한 뒤 늦게 올라온 옛 시각 기록도 새 기록',n==['호흡수 28 (와이파이 끊겼던 폰)'],n)
        # 5) 수의만/간호만 복사해도 늦게 올라온 다른 쪽 기록은 안 사라짐
        await pg.evaluate(ADD,['세파졸린 22 mg/kg IV',0,None]);await pg.evaluate("copyCare(find('care','h1'),'new','vet')");n=await pg.evaluate(NEW);t=await pg.evaluate("window.__cp.pop()");check('수의만 복사 뒤에도 늦게 온 간호 기록은 남음',n==['호흡수 28 (와이파이 끊겼던 폰)'] and '세파졸린' in t and '호흡수' not in t,(n,t))
        await pg.evaluate("copyCare(find('care','h1'),'new')");n=await pg.evaluate(NEW);check('전체 새 기록 복사 뒤 0건',n==[],n)
        # 6) 시계가 3분 빠른 기기의 기록: 복사한 뒤 또 새 기록으로 남지 않고, 그 뒤 기록은 빠지지 않음
        await pg.evaluate("window.__cp=[]");await pg.evaluate(ADD,['시계 빠른 폰 기록',180000,None]);await pg.evaluate("copyCare(find('care','h1'),'new')");n=await pg.evaluate(NEW)
        await pg.wait_for_timeout(30);await pg.evaluate(ADD,['그 다음 기록',0,None]);n2=await pg.evaluate(NEW)
        check('시계 빠른 기기 기록은 한 번만',n==[],n);check('그 뒤에 쓴 기록은 새 기록에 보임',n2==['그 다음 기록'],n2)
        # 7) 복사가 실패하면 '옮긴 기록'으로 치지 않음
        await pg.evaluate("window.__cf=true");r=await pg.evaluate("copyCare(find('care','h1'),'new')");n=await pg.evaluate(NEW);tx=await pg.evaluate("document.querySelector('#toast').textContent")
        check('복사 실패: 새 기록에 그대로 · 실패 안내',r is False and n==['그 다음 기록'] and '못했어요' in tx,(r,n,tx));await pg.evaluate("window.__cf=false")
        # 8) 보드에서 검진 SOAP를 복사해도 서버 PC 보관·재검 목록에 올라감
        WR.clear();await pg.evaluate("pcLoadCk()");await pg.wait_for_timeout(300);await pg.evaluate("S.pcSel='c1';pcRender();document.querySelector('[data-act=pccopy]').click()");await pg.wait_for_timeout(600)
        P=[x for _,x in WR];d8=await pg.evaluate("(()=>{const x=new Date();x.setMonth(x.getMonth()+1);return dStr(x)})()")
        check('보드 SOAP 복사 → 서버 PC 보관 요청',any('/ckq/2222_' in x for x in P),P)
        check('보드 SOAP 복사 → 재검 목록',(get(f'/rooms/{ROOM}/rcl/2222') or {}).get('rc')==d8,get(f'/rooms/{ROOM}/rcl/2222'))
        # 9) 지난 요검사 불러오기 버튼이 눌림
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200);WR.clear();await pg.evaluate("const b=document.createElement('button');b.dataset.act='uaold';b.dataset.id='c1';document.body.appendChild(b);b.click();b.remove()");await pg.wait_for_timeout(500)
        check('지난 요검사 불러오기: 서버 PC에 요청이 나감',any('/labreq/2222' in x for _,x in WR),WR)
        # 10) 폰에서 복사한 것은 PC 보드의 새 기록에 그대로
        ph=await page(b,errs,viewport={'width':390,'height':844},is_mobile=True,has_touch=True,user_agent='Mozilla/5.0 (Linux; Android 14; SM-S921N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36')
        await ph.evaluate(ADD,['폰에서 쓴 기록',0,None]);r=await ph.evaluate("copyCare(find('care','h1'),'new')");n=await ph.evaluate(NEW);tx=await ph.evaluate("document.querySelector('#toast').textContent")
        check('폰 복사: 복사는 되고 새 기록에는 그대로 · 안내',r and '폰에서 쓴 기록' in n and '그대로 남아요' in tx,(n,tx))
        # 11) 새벽 1시(한국)에 퇴원해도 그날 날짜로 적힘
        k=await b.new_context(timezone_id='Asia/Seoul');kp=await k.new_page();await kp.clock.install(time='2026-12-23T16:10:00Z');await kp.route(re.compile(r'^https://'),handle)
        await kp.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');v=await kp.evaluate("[nowDT(),ckRcOf({soap:{p:'Recheck in 1 month'}})]")
        check('새벽 1시 10분: 오늘 날짜로 적힘',v[0].startswith('2026-12-24 01:') and v[1]=='2027-01-24',v)
        check('페이지 오류 없음',not errs,errs);print('errors',errs)
        await b.close()
asyncio.run(main())
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
