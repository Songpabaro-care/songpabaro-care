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
BLOCK=[]
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1); hd=r.headers
    await asyncio.sleep(0.15)
    if any('/'+x in path for x in BLOCK): return await route.fulfill(status=401,headers=H,json={'error':'Permission denied'})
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
        # 2-1) 카드가 빠져도 묻지 않고 바로 맞추고 기록을 남김 (1/2 코드맨) · 옛 확장이거나 너무 많이 빠지면 먼저 보여 줌
        RM=DB['rooms']['songpa-baro-care']
        async def prev(i,v,lines,ask='[]',dt=110):
            RM.pop('ilreq',None)
            await pg.evaluate("([i,v,l,a,d])=>{IL.auto=true;IL.at=0;IL.mine=i;ST.ilres={v:{t:Date.now()+d,id:i,v,apply:false,lines:l,ask:JSON.parse(a),n:{},mode:'status'}};ilOn()}",[i,v,lines,ask,dt]);await pg.wait_for_timeout(600)
        async def applied(lines,dt,ask='[]'):
            await pg.evaluate("([l,a,d])=>{ST.ilres={v:{t:Date.now()+d,id:IL.mine,by:'접수실 PC',v:514,apply:true,lines:l,ask:JSON.parse(a),n:{},mode:'status'}};ilOn()}",[lines,ask,dt]);await pg.wait_for_timeout(600)
        out='📤 퇴원 처리 · 호텔 · 멍1 #101'
        await prev('b0',None,[out]);ok('옛 확장이면 카드 빼는 반영을 막고 보여 줌',await pg.locator('#ilM.open:has-text("반영을 막았어요")').count()==1 and await pg.locator('#ilM [data-act=ilapply]').count()==0 and not RM.get('ilreq'))
        await pg.evaluate("$('#ilM').classList.remove('open')")
        await prev('b1',514,[out]*5,dt=130);ok('너무 많이 빠지면 바로 안 바꾸고 보여 줌',await pg.locator('#ilM.open:has-text("평소보다 많아요")').count()==1 and await pg.locator('#ilM [data-act=ilapply]').count()==1 and not RM.get('ilreq'))
        await pg.evaluate("$('#ilM').classList.remove('open')")
        RM['illog']={'1000':{'t':1000,'by':'옛','lines':['옛 기록']}}
        await prev('b2',514,[out,'✅ 새로 등록 · 외래 · 보리 #777'],dt=150);rq=RM.get('ilreq') or {}
        ok('카드가 빠져도 창 없이 바로 반영 요청',await pg.locator('#ilM.open').count()==0 and rq.get('apply') is True and rq.get('from')=='b2',rq)
        await applied([out,'✅ 새로 등록 · 외래 · 보리 #777','✋ 그대로 둠 · x'],900)
        t=await pg.evaluate("document.body.innerText");ok('알림에 건수와 빠진 카드 수','2건 · 빠진 카드 1개' in t and await pg.locator('#ilM.open').count()==0)
        lg=RM.get('illog') or {};ok('서버에 기록 · 7일 지난 것은 지움',len(lg)==1 and '1000' not in lg and list(lg.values())[0]['lines'][0]==out and list(lg.values())[0]['by']=='접수실 PC',lg)
        await pg.evaluate("ilLog()");await pg.wait_for_timeout(600);t=await pg.locator('#ilS').inner_text()
        ok('기록 보기: 시각·누른 곳·바꾼 줄·되돌리기',all(x in t for x in ('2건','빠진 카드 1개','접수실 PC',out,'보리 #777','되돌리기')),t)
        await pg.screenshot(path='/tmp/illog.png')
        RM['illog']={};BLOCK.append('illog');await pg.evaluate("ilLog()");await pg.wait_for_timeout(600);t=await pg.locator('#ilS').inner_text()
        ok('서버에 못 적는 병원이어도 이 기기 기록은 보임','이 기기에 남은 것만' in t and out in t,t);BLOCK.clear()
        await pg.evaluate("$('#ilM').classList.remove('open')")
        await prev('b3',514,['🏥 멍2 #102 · 외래 → 입원'],dt=1200);await applied(['⚠ 실패 · 🏥 멍2 #102 · 외래 → 입원 · 그 사이 카드가 없어졌어요'],1500)
        ok('못 한 것이 있으면 결과 창을 보여 줌',await pg.locator('#ilM.open:has-text("⚠ 실패")').count()==1)
        await pg.evaluate("$('#ilM').classList.remove('open')")
        await pg.evaluate("()=>{S.dis=[{id:'z',name:'초코',chartNo:'9',dischargedAt:'2026-12-28 00:20',dischargedTs:Date.now(),autoOut:'인투링크 호텔 목록에 없음'}];setRoom('care');renderDis()}")
        ok('퇴원 명단에 저절로 빠진 까닭이 보임','자동: 인투링크 호텔 목록에 없음' in await pg.locator('#dis').inner_text())
        # 2-2) 날수가 안 맞는 호텔 줄: 아이마다 고르기 (12/28)
        c0,c1=await pg.evaluate("S.p.care.filter(p=>cat(p)==='외래').slice(0,2).map(p=>p.id)")
        ask=json.dumps([{'id':c0,'nm':'가 #1','kind':'호텔','dt':'12-24'},{'id':c1,'nm':'나 #2','kind':'호텔','dt':'12-22'}])
        await prev('q1',514,['🏥 멍 · 외래 → 입원'],ask,1700);rq=RM.get('ilreq') or {};ok('나머지는 바로 반영',rq.get('apply') is True and await pg.locator('#ilM.open').count()==0,rq)
        await applied(['🏥 멍 · 외래 → 입원'],1900,ask);ok('맞춘 뒤 호텔인지 골라야 하는 아이만 물어봄',await pg.locator('#ilM.open [data-act=ilpick]').count()==4)
        await pg.screenshot(path='/tmp/ilask.png')
        await pg.click(f'#ilM [data-act=ilpick][data-id="{c0}"][data-v="호텔"]');await pg.wait_for_timeout(300);await pg.click(f'#ilM [data-act=ilpick][data-id="{c1}"][data-v=""]');await pg.wait_for_timeout(300)
        ok('누른 아이만 호텔로, 나머지는 외래 그대로',await pg.evaluate("([a,b])=>{const f=i=>S.p.care.find(p=>p.id===i);return cat(f(a))==='호텔'&&f(a).catBy==='manual'&&cat(f(b))==='외래'}",[c0,c1]) and await pg.locator('#ilM [data-act=ilpick]').count()==0)
        await pg.evaluate("$('#ilM').classList.remove('open')")
        # 3) login error
        await pg.evaluate("()=>{IL.auto=true;IL.mine='a3';ST.ilres={v:{t:Date.now()+2200,id:'a3',apply:false,err:'인투링크 로그인이 풀렸어요',lines:[],n:{}}};ilOn()}");await pg.wait_for_timeout(500)
        ok('로그인 풀림 안내 창',await pg.locator('#ilM.open:has-text("로그인이 풀린 것 같아요")').count()==1)
        for k,x,t in (('a4','','인투링크가 지금 안 열려요'),('a5','deny:true,','인투링크가 접속을 거부했어요')):
            await pg.evaluate("([k,d])=>{IL.auto=true;IL.mine=k;ST.ilres={v:{t:Date.now()+(k==='a4'?2300:2400),id:k,down:true,...(d?{deny:true}:{}),apply:false,err:'인투링크가 안 열려요 (시험)',lines:[],n:{}}};ilOn()}",[k,x]);await pg.wait_for_timeout(400)
            ok('안내 창: '+t,await pg.locator('#ilM.open:has-text("%s")'%t).count()==1 and await pg.locator('#ilM [data-act=ilapply]').count()==0)
        await pg.screenshot(path='/tmp/ildown.png')
        print('\n'.join(LOG));print('errors',errs);await b.close()
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
