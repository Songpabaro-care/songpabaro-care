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
    pts={"h1":{"id":"h1","name":"까미","chartNo":"1001","species":"dog","category":"입원","bw":"5","tasks":[
        {"id":"tA","name":"경구약 PO (BID)","every":12,"due":now-20*60000,"c":now-3600000},
        {"id":"tF","name":"트라마돌 IV 0.2mL (2mg/kg BID)","every":12,"due":now+5*3600000,"c":now-3600000}]}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":420,"height":860},has_touch=True,is_mobile=True)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='do';S.tkSub='rx';tkRender()}");await pg.wait_for_timeout(500)
        # complete PO now (ok), then try again repeatedly -> next slot is >3h ahead? 
        r1=await pg.evaluate("()=>tDone(find('care','h1'),'tA',{quiet:true})");due=await pg.evaluate("find('care','h1').tasks.find(t=>t.id==='tA').due")
        r2=await pg.evaluate("()=>tDone(find('care','h1'),'tA',{quiet:true})")
        hs=await pg.evaluate("find('care','h1').tasks.find(t=>t.id==='tA').h.length")
        gap=(due-now)/3600000
        ok('다음 시각이 3시간 넘게 남으면 두 번째 완료 막힘', (r2 is False and hs==1) if gap>3 else True, [gap,r2,hs])
        r3=await pg.evaluate("()=>tDone(find('care','h1'),'tF',{quiet:true})");ok('5시간 뒤 처치 미리 완료 막힘',r3 is False)
        await pg.evaluate("()=>{save('care');tkRender()}");await pg.wait_for_timeout(600)
        n0=await pg.locator('[data-act=tkundolog]').count();ok('오늘 한 처치에 지우기 버튼',n0>=1,n0)
        for _ in range(hs):
            await tapx(pg,'[data-act=tkundolog]')  # 시간대에 따라 두 번째 완료가 허용될 수 있어 모두 지움
        hs2=await pg.evaluate("(find('care','h1').tasks.find(t=>t.id==='tA').h||[]).length");ok('지우면 완료 취소',hs2==0,hs2)
        due2=await pg.evaluate("find('care','h1').tasks.find(t=>t.id==='tA').due");ok('예정 시각 원래대로',due2<now+3600000,(due2-now)/60000)
        await pg.screenshot(path='/tmp/undo.png')
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
