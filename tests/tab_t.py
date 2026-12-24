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
    def T(i,n,late=False): return {"id":"t%d"%i,"name":n,"every":12,"due":now+(-90 if late else 40)*60000,"c":now-3600000}
    pts={"h1":{"id":"h1","name":"까미","chartNo":"1001","species":"dog","category":"입원","bw":"5.53","dx":"췌장염, 당뇨","sex":"F/S","tasks":[T(1,"세파졸린 IV 1.1mL (20mg/kg BID)",True),T(2,"경구약 PO · 메트로 (BID)")]},
         "h2":{"id":"h2","name":"단추","chartNo":"1002","species":"dog","category":"입원","bw":"4.75","dx":"IVDD","tasks":[T(3,"트라마돌 IV 0.2mL (2mg/kg BID)")]},
         "h3":{"id":"h3","name":"골드","chartNo":"1003","species":"dog","category":"호텔","bw":"8.97"},
         "h4":{"id":"h4","name":"먼지","chartNo":"1004","species":"cat","category":"호텔","bw":"6.7","tasks":[T(4,"경구약 PO · 아포퀠 (SID)")]}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치 태블릿","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":pts}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        for (w,h,nm) in [(1920,1080,'pc'),(1280,800,'tab')]:
            pg=await (await b.new_context(viewport={"width":w,"height":h},has_touch=True)).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https://'),handle)
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
            await pg.evaluate("scrOpen('tab')");await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'/tmp/tab_{nm}.png')
            if nm=='pc':
                sp=await pg.locator('#tabsplit').bounding_box();ok('칸막이 보임',sp is not None,sp)
                await pg.mouse.move(sp['x']+5,sp['y']+300);await pg.mouse.down();await pg.mouse.move(520,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                for W in (760,1000):
                    await pg.mouse.move(await pg.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabw'))||300")+5,sp['y']+300);await pg.mouse.down();await pg.mouse.move(W,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                    cols=await pg.evaluate("getComputedStyle(document.querySelector('.tabls')).gridTemplateColumns.split(' ').length")
                    ok(f'폭 {W}px 목록 줄 수',cols>=2,cols)
                    await pg.screenshot(path=f'/tmp/tab_w{W}.png')
                await pg.mouse.move(1005,sp['y']+300);await pg.mouse.down();await pg.mouse.move(520,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                ok('칸막이로 폭 조절',abs(await pg.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabw'))")-520)<5)
                await tapx(pg,'[data-act=scrz][data-k=tab][data-v="1"]');await tapx(pg,'[data-act=scrz][data-k=tab][data-v="1"]')
                ok('태블릿 화면에 오더 글씨 버튼 없음',await pg.locator('[data-act=qofs]').count()==0)
                ok('글씨 크기',await pg.evaluate("tabZ()")>1.2,await pg.evaluate("tabZ()"))
                await pg.screenshot(path='/tmp/tab_pc2.png')
                await pg.evaluate("()=>{const b=[...document.querySelectorAll('#tk button')].find(x=>/처치표 만들기/.test(x.textContent));b.click()}");await pg.wait_for_timeout(500)
                for nm2 in ['세파졸린','트라마돌','파모티딘']:
                    await tapx(pg,f'#tk .rxc:has-text("{nm2}")');await tapx(pg,'#tk [data-act=rxaddc]')
                await tapx(pg,'#tk [data-act=cartfold]')
                ok('고른 처치 펼침',await pg.evaluate("S.cartOpen")==True)
                await tapx(pg,'#tk .rxc:has-text("덱사메타손")')
                bb=await pg.locator('#tk [data-act=rxaddc]').bounding_box();cb=await pg.locator('#jCart').bounding_box()
                ok('약 고르면 고른 처치 접힘·담기 안 가림',await pg.evaluate("S.cartOpen")==False and bb and cb and bb['y']+bb['height']<=cb['y'],[bb,cb])
                await pg.screenshot(path='/tmp/tab_fold.png')
                await pg.evaluate("()=>{THEME_SET('dark')}")
                await tapx(pg,'#tk [data-act=tksdon]');await tapx(pg,'#tk [data-act=tksel]',0);await pg.wait_for_timeout(700)
                bb=await pg.locator('#tk [data-act=tkdelsel]').bounding_box();vh=await pg.evaluate("innerHeight")
                ok('지우기 버튼 보임',bb and bb['y']+bb['height']<=vh and await pg.locator('#jCart').count()==0,bb)
                await pg.screenshot(path='/tmp/tab_sd.png')
                await tapx(pg,'#tk [data-act=tksdoff]');await pg.evaluate("()=>{THEME_SET('light')}")
                await pg.screenshot(path='/tmp/tab_cart.png')
                await pg.evaluate("()=>{scrClose();scrOpen('tx')}");await pg.wait_for_timeout(800)
                await tapx(pg,'[data-act=scrz][data-k=tx][data-v="1"]')
                ok('현황판 글씨 따로',await pg.evaluate("scrZ('tx')")!=await pg.evaluate("scrZ('tab')"),[await pg.evaluate("scrZ('tx')"),await pg.evaluate("scrZ('tab')")])
                ok('현황판에 오더 글씨 버튼 없음',await pg.locator('[data-act=qofs]').count()==0)
                await pg.screenshot(path='/tmp/tx_pc.png')
                await pg.evaluate("()=>{scrClose();scrOpen('chat')}");await pg.wait_for_timeout(800)
                ok('채팅 화면엔 오더 글씨 그대로',await pg.locator('[data-act=qofs]').count()==1)
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
