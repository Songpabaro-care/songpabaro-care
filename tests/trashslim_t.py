# 휴지통: 큰 항목은 방에 요약만 + trq로 서버 PC에 · 복구는 trq 또는 labreq tr-키(서버 PC 응답)로 · 작은 항목은 그대로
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
    if r.method=='POST':
        if isinstance(v,dict) and isinstance(v.get('t'),dict): v['t']=int(time.time()*1000)
        k='-N%d'%(time.time()*1e6);setp(path+'/'+k,v);return await route.fulfill(headers=H,json={"name":k})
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
    big={"id":"pbig","name":"큰아이","chartNo":"300","category":"입원","logs":[{"id":"l%d"%i,"text":"기록 내용 "*10} for i in range(60)]}
    care={"pbig":big,"psm":{"id":"psm","name":"작은아이","chartNo":"301","category":"외래"}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":care}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":1200,"height":860})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        R=lambda:DB['rooms']['songpa-baro-care']
        kb=await pg.evaluate("trashPut('patient','큰아이',{room:'care',p:S.p.care.find(c=>c.id==='pbig')})")
        ks=await pg.evaluate("trashPut('patient','작은아이',{room:'care',p:S.p.care.find(c=>c.id==='psm')})")
        tr=R()['trash'];trq=R().get('trq') or {}
        ok('큰 항목: 방 휴지통엔 요약만',tr[kb].get('slim')==1 and 'data' not in tr[kb],list(tr[kb].keys()))
        ok('큰 항목: trq에 전체',kb in trq and len(trq[kb]['data']['p']['logs'])==60)
        ok('작은 항목: 그대로 방에',('data' in tr[ks]) and ks not in trq)
        ok('방 휴지통 크기 작음',len(json.dumps(tr,ensure_ascii=False))<1500,len(json.dumps(tr,ensure_ascii=False)))
        # 지운 상태로 만들고 복구(trq 경로)
        await pg.evaluate("S.p.care=[];S.trash=null");await pg.evaluate("trOpen()");await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelector('[data-act=trrest][data-k=\"%s\"]').click()"%kb);await pg.wait_for_timeout(1500)
        c=await pg.evaluate("S.p.care.filter(x=>x.id==='pbig').map(x=>[x.id,(x.logs||[]).length])")
        ok('trq에서 복구',c==[['pbig',60]],c)
        ok('복구 뒤 방에서 지움',kb not in (R().get('trash') or {}) and kb not in (R().get('trq') or {}))
        # 서버 PC가 가져간 뒤(trq 없음) → labreq tr-키 로 받기
        kb2=await pg.evaluate("trashPut('patient','큰아이2',{room:'care',p:%s})"%json.dumps(big,ensure_ascii=False))
        full=R()['trq'].pop(kb2)
        await pg.evaluate("S.p.care=[];S.trash=null;S.trFull=null")
        async def srv():
            for _ in range(40):
                await asyncio.sleep(0.2)
                lr=(R().get('labreq') or {})
                if 'tr-'+kb2 in lr:
                    DB.setdefault('labx',{}).setdefault('songpa-baro-care',{})['tr-'+kb2]={"t":now,"n":1,"rec":full};SEEN.append(1);return
        R()['care_patients']={};SEEN=[]
        t=asyncio.ensure_future(srv())
        await pg.evaluate("trOpen()");await pg.wait_for_timeout(800)
        await pg.evaluate("document.querySelector('[data-act=trrest][data-k=\"%s\"]').click()"%kb2);await pg.wait_for_timeout(6000);await t
        c=await pg.evaluate("S.p.care.filter(x=>x.id==='pbig').map(x=>[x.id,(x.logs||[]).length])")
        ok('서버 PC(labreq tr-)에서 복구',c==[['pbig',60]] and SEEN==[1],c)
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
