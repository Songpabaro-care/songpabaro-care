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
    care={"pj":{"id":"pj","name":"#999","chartNo":"999","category":"외래","auto":"ilfix"}}
    care["pj"]["id"]="p-care-%d-999"%(now-60000); care={care["pj"]["id"]:care["pj"]}
    dis={"pa":{"id":"pa","name":"까미","chartNo":"101","category":"입원","dischargedTs":now-600000,"syncOut":"ilfix","autoOut":"x","logs":[{"id":"l1","text":"a"}]},
         "pold":{"id":"pold","name":"옛날","chartNo":"5","dischargedTs":now-86400000*2,"syncOut":"ilfix"}}
    tr={"t1":{"t":now-500000,"by":"인투링크 맞추기","kind":"patient","label":"보리","data":{"room":"care","p":{"id":"pb","name":"보리","chartNo":"102","category":"외래"}}}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":care,"discharged_patients":dis,"trash":tr,"config":{"sync":{"ilApply":True}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":1200,"height":860})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("ilUndo()");await pg.wait_for_timeout(2500)
        ids=sorted(await pg.evaluate("S.p.care.map(c=>c.id)"))
        ok('복구됨(퇴원·지움) + 빈 카드 지움',ids==['pa','pb'],ids)
        R=DB['rooms']['songpa-baro-care']
        dk=sorted((R.get('discharged_patients') or {}).keys());ok('퇴원 목록에서 빠짐',('pa' not in dk),dk)
        ok('바로 반영 설정 꺼짐',(R.get('config') or {}).get('sync',{}).get('ilApply') is False,R.get('config'))
        sv=sorted((R.get('care_patients') or {}).keys());ok('서버에도 저장',sv==['pa','pb'],sv)
        await pg.evaluate("()=>{IL.at=0;ilReq(true,'x')}");await pg.wait_for_timeout(800)
        ok('반영 요청 막힘',(R.get('ilreq') or {}).get('apply') is False,R.get('ilreq'))
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
