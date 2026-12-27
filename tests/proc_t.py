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
        T("hr","심박수 측정",4,-10),T("bw","배변·배뇨 확인",4,-10),T("po","경구약 PO (BID)",12,-10)]}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":420,"height":860},has_touch=True,is_mobile=True)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        rx=await pg.evaluate("()=>tasksOf(find('care','h1')).filter(isRx).map(t=>t.id).sort()")
        mon=await pg.evaluate("()=>tasksOf(find('care','h1')).filter(isMon).map(t=>t.id).sort()")
        ok('약물 및 처치 탭',rx==sorted(['rx','xr','dr','ear','po']),rx)
        ok('바이탈·관찰 탭',mon==sorted(['xr','dr','ear','hr','bw','po']),mon)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='do';S.tkSub='rx';tkRender()}");await pg.wait_for_timeout(500)
        lab=await pg.evaluate("document.querySelector('#tk [data-act=tksub][data-v=rx]').textContent");ok('탭 이름',('약물 및 처치' in lab),lab)
        await pg.screenshot(path='/tmp/proc_rx.png')
        # tick: X-ray (plain) then dressing (popup)
        await tapx(pg,'#tk [data-act=tick][data-t=dr]')
        ok('세트에서 드레싱 누르면 입력 창',await pg.locator('#chm.open').count()==1)
        await pg.evaluate("chClose()")
        # complete X-ray from mon grid via tDone, check rx side done
        await pg.evaluate("()=>{tDone(find('care','h1'),'xr');}");await pg.wait_for_timeout(500)
        ok('한쪽 완료 → 양쪽 사라짐(1회 처치)',await pg.evaluate("()=>!tasksOf(find('care','h1')).some(t=>t.id==='xr')"))
        # vitals row: procedures not pre-checked
        await pg.evaluate("()=>{S.tkSub='mon';tkRender()}");await pg.wait_for_timeout(400)
        await pg.evaluate("()=>{const p=find('care','h1');const L=tasksOf(p).filter(t=>isMon(t)&&t.due===tasksOf(p).find(x=>x.id==='hr').due);rowOpen(p,L,L[0].due)}");await pg.wait_for_timeout(400)
        pl=await pg.evaluate("()=>S.vt.pl.map(P=>[P.tid,P.on])");ok('바이탈 줄 기록에서 처치는 기본 체크 안 됨',all((not on) for tid,on in pl if tid in('ear',)) and any(tid=='po' and on for tid,on in pl),pl)
        await pg.evaluate("vitClose()")
        await pg.evaluate("scrOpen('tx')");await pg.wait_for_timeout(600)
        n=await pg.locator('.txr:has-text("귀 세척")').count();ok('현황판에는 한 줄',n==1,n)
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
