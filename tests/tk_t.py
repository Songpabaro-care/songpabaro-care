# 같은 환축에 두 기기가 동시에 처치를 추가·완료해도 사라지지 않는지 (ETag 지원/미지원 둘 다)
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
OFF=set()
async def handle(route,who=0):
    r=route.request;u=r.url
    if who in OFF and r.method!="GET" and "firebasedatabase" in u: return await route.abort()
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
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","room":"1","chartNo":"1","species":"dog","category":"입원","tasks":[{"id":"t0","name":"기존 처치","every":4,"due":1}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];pgs=[]
        for _ in range(2):
            ctx=await b.new_context();pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https://'),(lambda w:(lambda rt:handle(rt,w)))(len(pgs)))
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500);pgs.append(pg)
        add="""(t)=>{const p=S.p.care.find(x=>x.id==='h1');(p.tasks=p.tasks||[]).push({id:'t'+t,name:t,every:4,due:Date.now()});save('care')}"""
        done="""()=>{const p=S.p.care.find(x=>x.id==='h1');const t=p.tasks.find(x=>x.id==='t0');t.h=(t.h||[]);t.h.push({t:Date.now(),lid:'x'+Math.random()});t.n=(t.n||0)+1;save('care')}"""
        for i in range(6):
            await asyncio.gather(pgs[0].evaluate(add,'A'+str(i)),pgs[1].evaluate(add,'B'+str(i)),pgs[1].evaluate(done))
            await pgs[0].wait_for_timeout(250)
        await pgs[0].wait_for_timeout(4000)
        # 오프라인 시나리오: B가 끊긴 채 처치 완료·추가 → 그 사이 A가 추가 → B가 서버 최신본을 받은 뒤 다시 연결되어 저장
        OFF.add(1)
        await pgs[1].evaluate(done);await pgs[1].evaluate(add,'Boff');await pgs[1].wait_for_timeout(800)
        await pgs[0].evaluate(add,'Awhile');await pgs[0].wait_for_timeout(1500)
        await pgs[1].evaluate("()=>{const v=JSON.parse(JSON.stringify(window.__db||null))}")
        await pgs[1].evaluate("(v)=>ingest('care',v,true)",get('/rooms/songpa-baro-care/care_patients'))
        OFF.discard(1);await pgs[1].evaluate("()=>retryAll()");await pgs[1].wait_for_timeout(6000)
        L=get('/rooms/songpa-baro-care/care_patients/h1/tasks') or []
        names=[x['name'] for x in (L if isinstance(L,list) else L.values()) if x]
        exp=['A'+str(i) for i in range(6)]+['B'+str(i) for i in range(6)]+['기존 처치','Boff','Awhile']
        t0=[x for x in (L if isinstance(L,list) else L.values()) if x and x['id']=='t0']
        print('ETag' if ETAG else 'noETag','tasks',len(names),'/',len(exp),'missing',[t for t in exp if t not in names],'t0 h',len((t0[0].get('h') or [])) if t0 else None,'/ 7')
        print('errors',errs)
        await b.close()
asyncio.run(main())
