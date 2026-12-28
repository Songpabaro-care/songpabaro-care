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
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{f"p{i}":{"id":f"p{i}","name":f"멍{i}","chartNo":str(100+i),"category":"외래","auto":"lis"} for i in range(10)}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={"width":1200,"height":860})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        T="Date.now()+1000"
        # 1) normal preview -> auto apply request
        await pg.evaluate("()=>{IL.auto=true;IL.mine='a1';IL.seen=1;ST.ilres={v:{t:Date.now()+5,id:'a1',apply:false,lines:['🏥 멍1 #101 · 외래 → 입원','✋ 그대로 둠 · x'],n:{},mode:'status'}};ilOn()}");await pg.wait_for_timeout(800)
        rq=DB['rooms']['songpa-baro-care'].get('ilreq') or {}
        ok('미리보기 뒤 자동 반영 요청',rq.get('apply') is True and rq.get('from')=='a1',rq)
        ok('미리보기 창 안 뜸',await pg.locator('#ilM.open').count()==0)
        # applied result -> toast only
        mid=await pg.evaluate("IL.mine")
        await pg.evaluate("(m)=>{ST.ilres={v:{t:Date.now()+50,id:m,apply:true,lines:['🗑 정리 · 외래 · 멍1 #101'],n:{}}};ilOn()}",mid);await pg.wait_for_timeout(500)
        ok('반영 결과는 알림만',await pg.locator('#ilM.open').count()==0)
        # 2) suspicious: many removals -> preview with warn
        await pg.evaluate("()=>{IL.auto=true;IL.mine='a2';ST.ilres={v:{t:Date.now()+100,id:'a2',apply:false,lines:['🏥 멍1 #101 · 외래 → 입원'],n:{}}};ilOn()}");await pg.wait_for_timeout(500)
        ok('옛 확장이면 미리보기만',await pg.locator('#ilM.open:has-text("옛 버전")').count()==1 and await pg.locator('#ilM [data-act=ilapply]').count()==0)
        await pg.evaluate("$('#ilM').classList.remove('open')")
        # 2-1) 카드가 빠지는 줄이 하나라도 있으면 저절로 반영하지 않고 보여 줌 (12/28)
        for n,(v,cnt) in enumerate(((512,1),(None,0))):
            DB['rooms']['songpa-baro-care'].pop('ilreq',None)
            await pg.evaluate("([i,v])=>{IL.auto=true;IL.at=0;IL.mine=i;ST.ilres={v:{t:Date.now()+110+(v?0:20),id:i,v,apply:false,lines:['📤 퇴원 처리 · 호텔 · 멍1 #101'],n:{},mode:'status'}};ilOn()}",[f'b{n}',v]);await pg.wait_for_timeout(600)
            ok('빠질 카드가 1개여도 먼저 보여 줌 · 반영 요청 안 감'+('' if v else ' (옛 확장)'),await pg.locator('#ilM.open').count()==1 and not (DB['rooms']['songpa-baro-care'].get('ilreq') or {}).get('apply'))
            ok('반영 버튼은 5.12부터' if v else '옛 확장이면 반영을 막고 다시 설치하라고 안내',await pg.locator('#ilM [data-act=ilapply]').count()==cnt and await pg.locator('#ilM.open:has-text("%s")'%('카드가 빠져요' if v else '반영을 막았어요')).count()==1)
            await pg.evaluate("$('#ilM').classList.remove('open')")
        await pg.evaluate("()=>{S.dis=[{id:'z',name:'초코',chartNo:'9',dischargedAt:'2026-12-28 00:20',dischargedTs:Date.now(),autoOut:'인투링크 호텔 목록에 없음'}];setRoom('care');renderDis()}")
        ok('퇴원 명단에 저절로 빠진 까닭이 보임','자동: 인투링크 호텔 목록에 없음' in await pg.locator('#dis').inner_text())
        # 2-2) 날수가 안 맞는 호텔 줄: 아이마다 고르기 (12/28)
        c0,c1=await pg.evaluate("S.p.care.filter(p=>cat(p)==='외래').slice(0,2).map(p=>p.id)")
        DB['rooms']['songpa-baro-care'].pop('ilreq',None)
        await pg.evaluate("([a,b])=>{IL.auto=true;IL.at=0;IL.mine='q1';ST.ilres={v:{t:Date.now()+150,id:'q1',v:514,apply:false,lines:['🏥 멍 · 외래 → 입원'],ask:[{id:a,nm:'가 #1',kind:'호텔',dt:'12-24'},{id:b,nm:'나 #2',kind:'호텔',dt:'12-22'}],n:{},mode:'status'}};ilOn()}",[c0,c1]);await pg.wait_for_timeout(500)
        ok('고를 아이가 있으면 저절로 반영하지 않고 물어봄',await pg.locator('#ilM.open [data-act=ilpick]').count()==4 and not DB['rooms']['songpa-baro-care'].get('ilreq'))
        await pg.screenshot(path='/tmp/ilask.png')
        await pg.click(f'#ilM [data-act=ilpick][data-id="{c0}"][data-v="호텔"]');await pg.wait_for_timeout(300);await pg.click(f'#ilM [data-act=ilpick][data-id="{c1}"][data-v=""]');await pg.wait_for_timeout(300)
        ok('누른 아이만 호텔로, 나머지는 외래 그대로',await pg.evaluate("([a,b])=>{const f=i=>S.p.care.find(p=>p.id===i);return cat(f(a))==='호텔'&&f(a).catBy==='manual'&&cat(f(b))==='외래'}",[c0,c1]) and await pg.locator('#ilM [data-act=ilpick]').count()==0 and await pg.locator('#ilM [data-act=ilapply]').count()==1)
        await pg.evaluate("$('#ilM').classList.remove('open')")
        # 3) login error
        await pg.evaluate("()=>{IL.auto=true;IL.mine='a3';ST.ilres={v:{t:Date.now()+200,id:'a3',apply:false,err:'인투링크 로그인이 풀렸어요',lines:[],n:{}}};ilOn()}");await pg.wait_for_timeout(500)
        ok('로그인 풀림 안내 창',await pg.locator('#ilM.open:has-text("로그인이 풀린 것 같아요")').count()==1)
        for k,x,t in (('a4','','인투링크가 지금 안 열려요'),('a5','deny:true,','인투링크가 접속을 거부했어요')):
            await pg.evaluate("([k,d])=>{IL.auto=true;IL.mine=k;ST.ilres={v:{t:Date.now()+(k==='a4'?300:400),id:k,down:true,...(d?{deny:true}:{}),apply:false,err:'인투링크가 안 열려요 (시험)',lines:[],n:{}}};ilOn()}",[k,x]);await pg.wait_for_timeout(400)
            ok('안내 창: '+t,await pg.locator('#ilM.open:has-text("%s")'%t).count()==1 and await pg.locator('#ilM [data-act=ilapply]').count()==0)
        await pg.screenshot(path='/tmp/ildown.png')
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
