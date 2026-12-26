# 📱 처치 태블릿 큰 화면: 목록 폭 조절·줄 수 · 글씨 크기(화면마다 따로) · 🧰 예전 방식 칸(약 담기·장바구니·골라서 지우기)이 다시 그려져도 열린 채로 · 현황판 ＋주사로 들어가기 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/tab_t.py · 하나라도 틀리면 SOME FAILED + 종료 코드 1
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
GOOD=True
def ok(name,cond,info=''):
    global GOOD
    GOOD=GOOD and bool(cond);print(('PASS ' if cond else 'FAIL ')+name+(' · '+str(info) if info!='' else ''),flush=True)
async def tapx(pg,sel,i=0):
    # 한 번 못 누르면 한 번 더. 그래도 못 누르면 실패로 셈
    l=pg.locator(sel).nth(i)
    for k,ms in enumerate((4000,2500)):
        try:
            await l.scroll_into_view_if_needed(timeout=ms);await l.tap(timeout=ms);break
        except Exception as e:
            if k: ok('누르기 '+sel,False,str(e).split(chr(10))[0][:90])
            await pg.wait_for_timeout(400)
    await pg.wait_for_timeout(450)
SEEN="(s)=>{const e=document.querySelector(s);return !!(e&&e.checkVisibility())}"  # 접힌 칸 안에 있으면 안 보이는 것으로 셈
OLD='#tk details.shold > summary'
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
            pg=await (await b.new_context(viewport={"width":w,"height":h},has_touch=True)).new_page();pg.set_default_timeout(6000);pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https://'),handle)
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
            await pg.evaluate("scrOpen('tab')");await pg.wait_for_timeout(1200)
            await pg.screenshot(path=f'/tmp/tab_{nm}.png')
            COLS="getComputedStyle(document.querySelector('.tabls')).gridTemplateColumns.split(' ').length"
            if nm=='pc':
                # 처치 태블릿은 📋 처치표 만들기부터 열리고, 그때 목록은 표가 넓게 보이도록 한 줄이에요
                ok('📋 처치표 만들기부터 열림 · 이때 목록은 한 줄',await pg.evaluate("S.tkTab")=='plan' and await pg.evaluate(COLS)==1,[await pg.evaluate("S.tkTab"),await pg.evaluate(COLS)])
                await tapx(pg,'#tk [data-act=tktab][data-v=do]');ok('✅ 처치하기로 바꿈',await pg.evaluate("S.tkTab")=='do')
                sp=await pg.locator('#tabsplit').bounding_box();ok('칸막이 보임',sp is not None,sp)
                await pg.mouse.move(sp['x']+5,sp['y']+300);await pg.mouse.down();await pg.mouse.move(520,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                for W in (760,1000):
                    await pg.mouse.move(await pg.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabw'))||300")+5,sp['y']+300);await pg.mouse.down();await pg.mouse.move(W,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                    cols=await pg.evaluate(COLS)
                    ok(f'폭 {W}px 목록 줄 수 2 이상',cols>=2,cols)
                    await pg.screenshot(path=f'/tmp/tab_w{W}.png')
                await pg.mouse.move(1005,sp['y']+300);await pg.mouse.down();await pg.mouse.move(520,sp['y']+300,steps=8);await pg.mouse.up();await pg.wait_for_timeout(500)
                ok('칸막이로 폭 조절',abs(await pg.evaluate("parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--tabw'))")-520)<5)
                await tapx(pg,'[data-act=scrz][data-k=tab][data-v="1"]');await tapx(pg,'[data-act=scrz][data-k=tab][data-v="1"]')
                ok('태블릿 화면에 오더 글씨 버튼 없음',await pg.locator('[data-act=qofs]').count()==0)
                ok('글씨 크기',await pg.evaluate("tabZ()")>1.2,await pg.evaluate("tabZ()"))
                await pg.screenshot(path='/tmp/tab_pc2.png')
                await tapx(pg,'#tk [data-act=tktab][data-v=plan]')
                # 🧰 예전 방식으로 만들기: 처음엔 접혀 있고, 한 번 열면 약을 담아도·화면이 다시 그려져도 그대로 열려 있어야 해요 (여기서 다시 열어 주지 않음)
                ok('🧰 예전 방식 칸은 처음에 접혀 있음',not await pg.evaluate(SEEN,'#jRx'))
                await tapx(pg,OLD);ok('누르면 열림',await pg.evaluate(SEEN,'#jRx'))
                for nm2 in ['세파졸린','트라마돌','파모티딘']:
                    await tapx(pg,f'#tk .rxc:has-text("{nm2}")');await tapx(pg,'#tk [data-act=rxaddc]')
                    ok(f'{nm2} 담은 뒤에도 열려 있음',await pg.evaluate(SEEN,'#jRx') and await pg.evaluate("cartOf(find('care',S.tkId)).length")>0,await pg.evaluate("cartOf(find('care',S.tkId)).map(x=>x.key)"))
                await pg.evaluate("()=>{render();tkRender()}");await pg.wait_for_timeout(300)
                ok('다른 기기가 바꿔 화면이 다시 그려져도 열려 있음',await pg.evaluate(SEEN,'#jRx'))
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
                await tapx(pg,OLD);await pg.evaluate("tkRender()");await pg.wait_for_timeout(200)
                ok('접으면 접힌 채로 있음',not await pg.evaluate(SEEN,'#jRx'))
                await pg.evaluate("()=>{scrClose();scrOpen('tx')}");await pg.wait_for_timeout(800)
                await tapx(pg,'[data-act=scrz][data-k=tx][data-v="1"]')
                ok('현황판 글씨 따로',await pg.evaluate("scrZ('tx')")!=await pg.evaluate("scrZ('tab')"),[await pg.evaluate("scrZ('tx')"),await pg.evaluate("scrZ('tab')")])
                ok('현황판에 오더 글씨 버튼 없음',await pg.locator('[data-act=qofs]').count()==0)
                await pg.screenshot(path='/tmp/tx_pc.png')
                await pg.evaluate("()=>{scrClose();scrOpen('chat')}");await pg.wait_for_timeout(800)
                ok('채팅 화면엔 오더 글씨 그대로',await pg.locator('[data-act=qofs]').count()==1)
            else:
                # 현황판 칸 보기 → 💊 칸 → ⚙ 관리 → ＋ 주사: 호텔은 접이칸이 두 겹(🧰 안의 💉)이라 바깥 칸까지 열려야 보여요
                for pid,kind in (('h2','입원'),('h4','호텔')):
                    await pg.evaluate("()=>{const m=$('#tk');if(m)m.classList.remove('open');S.hOpen={};Q.txgSel='';Q.txgMg=false;scrClose();qls('txgrid','1');scrOpen('tx')}");await pg.wait_for_timeout(800)
                    await tapx(pg,f'td[data-act=txgsel][data-id={pid}][data-k=d]:not(:empty)');await tapx(pg,'.txgpr [data-act=txgmgt]');await tapx(pg,'.txgpr [data-act=tkat][data-v=jRx]');await pg.wait_for_timeout(700)
                    ok(f'현황판 ＋ 주사({kind}): 💉 주사 처방이 열린 채로 보임',await pg.evaluate("S.tkId")==pid and await pg.evaluate(SEEN,'#tk .rxc'),await pg.evaluate("S.tkId"))
        print('errors',errs);ok('errors 없음',not errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    ok('끝까지 실행',False,str(e).split(chr(10))[0][:200])
print('ALL OK' if GOOD else 'SOME FAILED');sys.exit(0 if GOOD else 1)
