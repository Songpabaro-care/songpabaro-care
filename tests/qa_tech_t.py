# 같은 환축에 두 기기가 동시에 기록해도 사라지지 않는지 (ETag 지원/미지원 둘 다)
import json,re,asyncio,hashlib,sys
from playwright.async_api import async_playwright
ETAG = '--noetag' not in sys.argv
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
    for k in ks[:-1]: o=o[int(k)] if isinstance(o,list) else o.setdefault(k,{})
    if isinstance(o,list):  # 배열의 한 칸만 쓰기 (tasks/3, logs/57)
        i=int(ks[-1]);o.extend([None]*(i+1-len(o)));o[i]={**(o[i] or {}),**v} if patch else v
    elif v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1); hd=r.headers
    await asyncio.sleep(0.15)
    if r.method=='GET':
        if hd.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        v=get(path);h=dict(H)
        if ETAG and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
        return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
    body=r.post_data
    if ETAG and r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,headers=H,json=get(path))
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(headers=H,json=v)

import time
LOG=[]
def ok(name,cond,info=''):
    LOG.append(('OK ' if cond else 'FAIL ')+name+(' · '+str(info) if info else ''))
async def tapx(pg,sel,i=0):
    l=pg.locator(sel).nth(i)
    for k in range(3):
        try:
            await l.scroll_into_view_if_needed(timeout=4000);await l.tap(timeout=4000);break
        except Exception as e:
            if k==2:LOG.append('FAIL tap '+sel+' · '+str(e).split(chr(10))[0][:90])
            await pg.wait_for_timeout(400)
    await pg.wait_for_timeout(450)
async def main():
    now=int(time.time()*1000)
    tasks=[{"id":"ta","name":"세파졸린 IV 0.95mL (20mg/kg BID)","every":12,"due":now-5*60000,"c":now-3600000,"rx":{"n":"세파졸린","d":20,"c":100,"f":"BID","i":0,"r":"IV"}},
           {"id":"tb","name":"트라마돌 IV 0.19mL (2mg/kg BID)","every":12,"due":now-5*60000,"c":now-3600000,"rx":{"n":"트라마돌","d":2,"c":50,"f":"BID","i":0,"r":"IV"}},
           {"id":"tc","name":"경구약 PO · 메트로 (BID)","every":12,"due":now-5*60000,"c":now-3600000},
           {"id":"td","name":"바이탈 측정","every":4,"due":now-5*60000,"c":now-3600000},
           {"id":"te","name":"배변·배뇨 확인","every":4,"due":now-5*60000,"c":now-3600000}]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치 태블릿","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"단추","chartNo":"1001","species":"dog","category":"입원","bw":"4.75","dx":"췌장염","tasks":tasks}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        mk=lambda vp:b.new_context(viewport=vp,device_scale_factor=1.5,is_mobile=True,has_touch=True)
        tab=await (await mk({"width":800,"height":1280})).new_page();vet=await (await mk({"width":400,"height":820})).new_page()
        for pg in (tab,vet):
            pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
            await pg.route(re.compile(r'^https://'),handle)
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded')
        await tab.wait_for_timeout(3000)
        # 1 technician: drug set
        await tab.evaluate("tkOpen('h1')");await tab.wait_for_timeout(500)
        if await tab.evaluate("S.tkTab")=='plan': await tab.tap('#tk [data-act=tktab][data-v=do]');await tab.wait_for_timeout(300)   # 넓은 화면의 큰 처치 창은 📋 처치표 만들기부터(12/27) → ✅ 처치하기 탭을 눌러요
        await tab.evaluate("()=>{S.tkSub='rx';tkRender()}");await tab.wait_for_timeout(400)
        n=await tab.locator('#tk [data-act=tick]').count();ok('약물 세트 체크칸',n==3,n)
        for i in range(n):
            await tapx(tab,'#tk [data-act=tick]',0 if False else i)
        await tab.wait_for_timeout(800)
        done=await tab.evaluate("()=>find('care','h1').tasks.filter(t=>(t.h||[]).length).map(t=>t.id)");ok('약물 3개 완료',sorted(done)==['ta','tb','tc'],done)
        await tab.screenshot(path='/tmp/qa_t1.png')
        # 2 vitals row via measurement window
        await tab.evaluate("()=>{S.tkSub='mon';tkRender()}");await tab.wait_for_timeout(400)
        gr=tab.locator('#tk [data-act=grow]')
        ok('바이탈 줄 기록 버튼',await gr.count()>0,await gr.count())
        await tapx(tab,'#tk [data-act=grow]')
        ok('측정 창 열림',await tab.locator('#vt.open').count()==1)
        await tapx(tab,'[data-act=vtap][data-k=hr]')
        for i in range(8):
            await tab.dispatch_event('#vtTap','pointerdown');await tab.wait_for_timeout(420)
        await tapx(tab,'[data-act=vtapok]')
        hr=await tab.evaluate("S.vt&&S.vt.v.hr");ok('탭으로 심박 세기',hr and 120<=hr<=170,hr)
        sv=tab.locator('.vtsv button');bx=await sv.bounding_box();ok('저장 버튼 화면 안',bx and bx['y']+bx['height']<=1280,bx)
        await tab.screenshot(path='/tmp/qa_t2.png')
        await tapx(tab,'[data-act=vtsave]');await tab.wait_for_timeout(800)
        done=await tab.evaluate("()=>find('care','h1').tasks.filter(t=>(t.h||[]).length).map(t=>t.id)");ok('바이탈·배변 완료',set(['tdhr','tdrr','tdt','te'])<=set(done),done)
        lg=await tab.evaluate("()=>find('care','h1').logs.slice(0,6).map(l=>l.text)");ok('기록 남음',any('HR' in x for x in lg),lg[:3])
        # 3 concurrency: vet adds while tech completes
        await vet.wait_for_timeout(1500)
        await vet.evaluate("()=>{const p=find('care','h1');(p.tasks=p.tasks||[]).push({id:'tv1',name:'파모티딘 IV 0.48mL (1mg/kg BID)',every:12,due:Date.now()+3600000});save('care')}")
        await tab.evaluate("()=>{const p=find('care','h1');tDone(p,'ta',{quiet:true});save('care')}")
        await vet.evaluate("()=>{const p=find('care','h1');(p.tasks=p.tasks||[]).push({id:'tv2',name:'메토클로프라마이드 CRI',every:4,due:Date.now()+3600000});save('care')}")
        await tab.wait_for_timeout(5000)
        srv=get('/rooms/songpa-baro-care/care_patients/h1/tasks');ids=sorted([x['id'] for x in (srv if isinstance(srv,list) else srv.values()) if x])
        ok('동시 사용 처치 보존',{'tv1','tv2','ta','tb','tc','tdhr','te'}<=set(ids),ids)
        # 4 dark mode screens
        await tab.evaluate("()=>{THEME_SET('dark');document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));tkOpen('h1');S.tkTab='do';S.tkSub='rx';tkRender()}");await tab.wait_for_timeout(600)
        await tab.screenshot(path='/tmp/qa_t3_dark.png')
        await tab.evaluate("()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/처치표 만들기/.test(x.textContent));b.click()}");await tab.wait_for_timeout(500)
        await tab.evaluate("()=>{const e=document.getElementById('jList');e&&e.scrollIntoView({block:'center'})}");await tab.wait_for_timeout(400)
        await tab.screenshot(path='/tmp/qa_t4_dark.png')
        await tab.evaluate("()=>{document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'));scrollTo(0,0)}");await tab.wait_for_timeout(400)
        await tab.screenshot(path='/tmp/qa_t5_dark.png')
        print('\n'.join(LOG));print('errors',errs)
        await b.close()
        if any(x.startswith('FAIL') for x in LOG): print('SOME FAILED');sys.exit(1)  # 예전엔 글자로만 찍고 끝나서 실패해도 통과로 세어졌음
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200]);sys.exit(1)
