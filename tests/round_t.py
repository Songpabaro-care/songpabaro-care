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
    def T(i,n,ev,m): return {"id":i,"name":n,"every":ev,"due":now+m*60000,"c":now-3600000}
    pts={"h1":{"id":"h1","name":"까미","chartNo":"1001","species":"dog","category":"입원","bw":"5","tasks":[
        T("rx","세파졸린 IV 1mL (20mg/kg BID)",12,-10),T("xr","흉부 방사선",0,-10),T("dr","드레싱",24,-10),T("ear","귀 세척",12,-10),
        T("hr","심박수 측정",4,-10),T("bt","체온 측정",4,-10),T("bw","배변·배뇨 확인",4,-10),T("po","경구약 PO (BID)",12,-10)]}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":1280,"height":860})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("scrOpen('tx',true)");await pg.wait_for_timeout(700)
        ok('현황판 전환 버튼',await pg.locator('#scr .qsw [data-act=scrsw]').count()>=2)  # 💬 채팅·검사 버튼이 늘어 3개
        await pg.screenshot(path='/tmp/sw_tx.png')
        await pg.locator('#scr [data-act=tkopen][data-id=h1]').first.click();await pg.wait_for_timeout(700)
        ok('현황판에서 열면 처치표 만들기부터(12/27 · 전에는 라운딩부터)',await pg.evaluate("S.tkTab")=='plan' and await pg.locator('#tk .sht').count()==1 and await pg.locator('#tk.rnd').count()==0)
        await pg.locator('#tk [data-act=tktab][data-v=do]').first.click();await pg.wait_for_timeout(500)
        ok('✅ 처치하기를 누르면 라운딩 보기',await pg.evaluate("S.tkSub")=='all' and await pg.locator('#tk.rnd').count()==1)
        g=await pg.locator('#tk table.grid').count();ok('표 2개(약물·처치 / 바이탈)',g==2,g)
        heads=await pg.evaluate("[...document.querySelectorAll('#tk table.grid')].map(t=>[...t.querySelectorAll('th.gh')].map(h=>h.textContent.slice(0,6)))")
        ok('처치는 위 표에만 한 번',sum('귀 세척' in h for H in heads for h in H)==1,heads)
        await pg.screenshot(path='/tmp/rnd.png')
        await pg.locator('#tk table.grid').nth(1).locator('[data-act=grow]').first.click();await pg.wait_for_timeout(500)
        pl=await pg.evaluate("()=>S.vt&&S.vt.pl?S.vt.pl.map(P=>P.tid):[]")
        ok('바이탈 표 줄 기록에 약물 없음',not any(t in('rx','ear','xr') for t in pl),pl)
        await pg.evaluate("vitClose()");await pg.evaluate("$('#tk').classList.remove('open')")
        await pg.locator('#scr [data-act=scrsw][data-v=tab]').click();await pg.wait_for_timeout(900)
        ok('태블릿으로 전환',await pg.evaluate("Q.view")=='tab' and await pg.evaluate("document.body.classList.contains('tkdock')"))
        await pg.locator('#scr [data-act=scrsw][data-v=tx]').click();await pg.wait_for_timeout(700)
        ok('현황판으로 돌아옴',await pg.evaluate("Q.view")=='tx' and not await pg.evaluate("document.body.classList.contains('tkdock')"))
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
