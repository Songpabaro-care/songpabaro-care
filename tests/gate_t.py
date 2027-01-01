# 🔐 기기 승인: 승인된 기기에 승인 요청 화면이 잘못 뜨지 않는지(승인 기록을 읽는 순간 인터넷이 끊김·서버가 바쁨·로그인 답이 잘림·두 창이 동시에 처음 켜짐)
#    진짜로 승인이 안 됐거나 풀린 기기는 그대로 막는지 · 케어 사진 앱(cam.html)은 승인이 확인되면 사진 화면으로 돌아오는지
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/gate_t.py (가짜 서버 · 다른 앱으로 확인: APP=http://… )
import asyncio,json,re,sys,os
from playwright.async_api import async_playwright
APP=os.environ.get('APP','http://127.0.0.1:8123');OUT=[];errs=[]
def ok(n,c,i=''): OUT.append(('PASS ' if c else 'FAIL ')+n+('' if c else ' · '+str(i)[:400]))
ROOM={"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0101","species":"dog","category":"입원"}},"checkup_patients":{}}
LOGIN="localStorage.setItem('sbok','1');localStorage.setItem('sbauth',JSON.stringify({uid:'UIDtest99ZZ',rt:'R'}));"
CACHE="localStorage.setItem('cc:songpa-baro-care:care',JSON.stringify({t:Date.now(),d:[{id:'h1',name:'초코',chartNo:'0101',species:'dog',category:'입원'}]}));"
KEEP="{const q=indexedDB.open('sbcam',1);q.onupgradeneeded=()=>q.result.createObjectStore('p',{keyPath:'id'});q.onsuccess=()=>{const t=q.result.transaction('p','readwrite');t.objectStore('p').put({id:'x1',t:Date.now()});t.oncomplete=()=>q.result.close()}}"
NKEEP="()=>new Promise(r=>{const q=indexedDB.open('sbcam',1);q.onupgradeneeded=()=>q.result.createObjectStore('p',{keyPath:'id'});q.onsuccess=()=>{const c=q.result.transaction('p').objectStore('p').count();c.onsuccess=()=>{q.result.close();r(c.result)}}})"
FAST="{const f=window.setInterval;window.setInterval=(a,ms,...r)=>f(a,ms===1e4?2000:ms===5000?1500:ms,...r)};"  # 다시 묻는 간격(10초·5초)만 줄여서 시험이 빨리 끝나게
class SV:
    """가짜 서버: dev=기기 기록(uid별) · read=''|'abort'|503|401(기기 기록 읽기) · tok=''|'cut'(로그인 답이 잘림)|'bad'(로그인이 못 쓰게 됨) · lst=환축 목록 읽기"""
    def __init__(s,dev=None,read='',tok='',lst=''): s.dev=dev if dev is not None else {"UIDtest99ZZ":{"name":"김간호 폰","ok":True}};s.read=read;s.tok=tok;s.lst=lst;s.sse=0;s.up=0;s.tk=0;s.patch=[];s.end=''
    async def h(s,route):
        r=route.request;u=r.url;J=lambda v,st=200:route.fulfill(status=st,content_type='application/json',body=json.dumps(v))
        if 'accounts:signUp' in u: s.up+=1;i='UIDnew%04d'%s.up;await asyncio.sleep(.15*s.up);return await J({"localId":i,"idToken":"T"+i,"refreshToken":"R"+i,"expiresIn":"3600"})
        if 'securetoken' in u:
            s.tk+=1
            if s.tok=='cut': return await route.fulfill(status=200,content_type='application/json',body='{"access_token":"T","expi')
            rt=(r.post_data or '').split('refresh_token=')[-1]
            if s.tok=='bad' and rt=='R': return await J({"error":{"message":"TOKEN_EXPIRED"}},400)
            i=rt[1:] or 'UIDtest99ZZ';return await J({"user_id":i,"id_token":"T"+i,"refresh_token":rt,"expires_in":"3600"})
        m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
        if not m: return await route.abort()
        q=m.group(1)
        if q.startswith('/devices/'):
            i=q.split('/')[2]
            if r.method=='PATCH': s.patch.append(json.loads(r.post_data));s.dev.setdefault(i,{}).update(s.patch[-1]);return await J({})
            if s.read=='abort': return await route.abort()
            if s.read=='old': return await (J({"error":"x"},401) if s.tk<2 else J(s.dev.get(i)))  # 낡은 로그인 표만 거절
            if s.read: return await J({"error":"x"},s.read)
            return await J(s.dev.get(i))
        if q.startswith('/admins'): return await (J(None) if 'UID' in q else J({"error":"Permission denied"},401))
        if r.headers.get('accept')=='text/event-stream': s.sse+=1;return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":ROOM})+"\n\n"+s.end)
        if '/care_patients' in q and s.lst: return await J({"error":"Permission denied"},s.lst)
        if q.endswith('_patients') and r.method=='GET': return await J({k:True for k in ROOM[q.split('/')[-1]]})
        k=q.split('/')
        return await J(ROOM['care_patients']['h1'].get(k[5]) if len(k)>5 and k[4]=='h1' and r.method=='GET' else None)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
        async def op(sv,ini,page,ctx=None):
            c=ctx or await b.new_context(viewport={'width':412,'height':860},has_touch=True,is_mobile=True)
            if not ctx: await c.add_init_script(FAST+"if(!localStorage.__i){localStorage.__i=1;"+ini+"}");await c.route(re.compile(r'^https://'),sv.h)
            g=await c.new_page();g.set_default_timeout(15000);g.nav=[];g.on('pageerror',lambda e:errs.append(str(e)));g.on('domcontentloaded',lambda f:g.nav.append(f.url.split('/')[-1]));await g.goto(f'{APP}/{page}',wait_until='domcontentloaded');return g
        gate=lambda g:g.evaluate("$('#gate')&&$('#gate').classList.contains('open')?$('#gateBody').textContent.replace(/\\s+/g,' '):''");ls=lambda g,k:g.evaluate("k=>localStorage.getItem(k)",k)
        async def seen(g): await g.wait_for_function("(typeof OKD!=='undefined'&&OKD)||(typeof $==='function'&&$('#gate')&&$('#gate').classList.contains('open'))");await g.wait_for_timeout(500)
        # ── 승인된 기기인데 확인하는 순간 문제가 생김
        async def lost(nm,**k):
            sv=SV(**k);g=await op(sv,LOGIN+CACHE+KEEP,'index.html');await seen(g)
            x=[await gate(g),await ls(g,'sbok'),await g.evaluate("(S.p.care||[]).map(p=>p.name)"),await g.evaluate(NKEEP),sv.up,json.loads(await ls(g,'sbauth'))['rt']]
            ok(f'{nm}: 승인 요청 화면이 안 뜨고 그대로 열림 · 승인 기억·목록·안 보낸 사진이 안 지워짐 · 새 기기가 되지 않음',x==['','1',['초코'],1,0,'R'],x)
            sv.read=sv.tok='';
            try: await g.wait_for_function("S.devName==='김간호 폰'",timeout=12000);z=True
            except Exception: z=False
            ok(f'{nm}: 인터넷이 돌아오면 저절로 다시 확인',z and await gate(g)=='',await g.evaluate("S.devName"));await g.context.close()
        async def first():
            sv=SV(read='abort');g=await op(sv,LOGIN.replace("localStorage.setItem('sbok','1');",''),'index.html');await seen(g);t=await gate(g);sv.read=''
            try: await g.wait_for_function("OKD&&!$('#gate').classList.contains('open')",timeout=12000);z=True
            except Exception: z=False
            ok('승인 기억이 없는 기기: 못 읽으면 "승인 요청"이 아니라 "연결할 수 없어요" · 돌아오면 저절로 열림','연결할 수 없어요' in t and '승인' not in t and z,(t,z));await g.context.close()
        async def using():
            sv=SV();g=await op(sv,LOGIN,'index.html');await g.wait_for_function("OKD&&S.devName");sv.read=503;await g.evaluate("(async()=>{RCK=0;await recheck()})()");await g.wait_for_timeout(300);x=[await gate(g),await g.evaluate("OKD"),await ls(g,'sbok')]
            ok('쓰는 중에 다시 확인하다 실패해도 화면을 안 막음',x==['',True,'1'],x)
            sv.read='';sv.dev["UIDtest99ZZ"]["ok"]=False;await g.evaluate("(async()=>{RCK=0;await recheck()})()");await seen(g);x=[await gate(g),await g.evaluate("OKD"),await ls(g,'sbok')]
            ok('쓰는 중에 원장님이 승인을 풀면 바로 막음','승인된 기기만' in x[0] and x[1:]==[False,None],x);await g.context.close()
        async def cut(nm,okd):
            sv=SV();g=await op(sv,LOGIN,'index.html');await g.wait_for_function("OKD&&S.devName");sv.read=503;sv.end='event: cancel\ndata: null\n\n'
            await g.evaluate("RCK=0;rsReopen()");await g.wait_for_function("!RS&&!!GPOLL");x=[await gate(g),await g.evaluate("OKD")];n=sv.sse;sv.end='';sv.read='';sv.dev["UIDtest99ZZ"]["ok"]=okd
            try: await g.wait_for_function("okd=>okd?!!RS&&!GPOLL:!OKD&&$('#gate').classList.contains('open')",arg=okd,timeout=12000);z=True
            except Exception: z=False
            y=[await gate(g),sv.sse-n];ok(nm,x==['',True] and z and ((y[0]=='' and y[1]>0) if okd else '승인된 기기만' in y[0]),(x,z,y));await g.context.close()
        # ── 진짜로 승인이 안 된 기기
        async def revoked(nm,**k):
            sv=SV(**k);g=await op(sv,LOGIN+CACHE+KEEP,'index.html');await seen(g);x=[await gate(g),await ls(g,'sbok'),await ls(g,'cc:songpa-baro-care:care'),await g.evaluate(NKEEP),await g.evaluate("OKD")]
            ok(f'{nm}: 막고 기억·목록·안 보낸 사진을 비움','승인된 기기만' in x[0] and x[1:]==[None,None,0,False],x);await g.context.close()
        async def denied():
            sv=SV(read=401);g=await op(sv,LOGIN+KEEP,'index.html');await seen(g);x=[await gate(g),await g.evaluate(NKEEP)];ok('서버가 권한 없음이라고 답하면 예전처럼 막음 (안 보낸 사진은 확인될 때까지 둠)','승인된 기기만' in x[0] and x[1]==1,x);await g.context.close()
        async def fresh():
            sv=SV(dev={});g=await op(sv,'','index.html');await seen(g);t=await gate(g);ok('처음 여는 브라우저: 코드와 왜 뜨는지 안내','NEW0001'[-6:] in t and '카카오톡' in t and '승인 요청' in t,t)
            await g.fill('#gName','박간호 폰');await g.click('[data-act=gatereq]');await g.wait_for_function("$('#gateBody').textContent.includes('이름으로')");t=await gate(g);await g.fill('#gName','박간호 태블릿');await g.wait_for_timeout(3400)
            ok('승인을 기다리는 동안 쓰던 이름이 안 지워짐',"'박간호 폰' 이름으로" in t and await g.input_value('#gName')=='박간호 태블릿',(t,await g.input_value('#gName')))
            sv.dev['UIDnew0001']['ok']=True
            try: await g.wait_for_function("OKD&&!$('#gate').classList.contains('open')",timeout=12000);z=True
            except Exception: z=False
            ok('승인하면 저절로 열림',z);await g.context.close()
        async def two():
            sv=SV(dev={});c=await b.new_context();await c.route(re.compile(r'^https://'),sv.h);g,h=await asyncio.gather(op(sv,'','index.html',c),op(sv,'','index.html',c));await seen(g);await seen(h);x=[await y.evaluate("AU.uid") for y in (g,h)]+[json.loads(await ls(g,'sbauth'))['uid']]
            ok('두 창을 동시에 처음 열어도 코드는 하나 (승인받은 뒤 또 묻지 않게)',x[0]==x[1]==x[2],(x,sv.up));await c.close()
        # ── 📸 케어 사진 앱
        NOOK=LOGIN.replace("localStorage.setItem('sbok','1');",'')
        async def cam(nm,ini,sv,act=None,n=0):
            g=await op(sv,ini,'cam.html');g.sv=sv
            if act: await act(g)
            try: await g.wait_for_function("n=>location.pathname.endsWith('cam.html')&&typeof showPick==='function'&&Q.length===n",arg=n,timeout=15000);z=True
            except Exception: z=False
            await g.wait_for_timeout(1000);ok(nm,z and g.url.endswith('/cam.html') and len(g.nav)<=3 and sv.sse==0,(z,g.nav,sv.sse));await g.context.close()
        async def appr(g):
            await g.wait_for_function("typeof $==='function'&&$('#gate')&&$('#gate').classList.contains('open')");await g.fill('#gName','박간호 폰');await g.click('[data-act=gatereq]');await g.wait_for_function("$('#gateBody').textContent.includes('이름으로')");g.sv.dev['UIDtest99ZZ']['ok']=True
        async def full(g):
            await g.wait_for_function("typeof track==='function'&&track()&&track().readyState==='live'&&$('#v').videoWidth>0");await g.click('#shot');await g.wait_for_function("Q.length===1&&!CAM.busy");await g.click('#done');await g.wait_for_function("PT.st==='auth'&&!PT.p");g.sv.lst=g.sv.read='';await g.click('[data-a=full]')
        async def deny():
            sv=SV(lst=401);g=await op(sv,LOGIN,'cam.html');await g.wait_for_function("typeof track==='function'&&track()&&track().readyState==='live'&&$('#v').videoWidth>0");await g.click('#shot');await g.wait_for_function("Q.length===1&&!CAM.busy");await g.click('#done');await g.wait_for_function("PT.st==='deny'&&!PT.p");t=await g.inner_text('#pk')
            n=await g.locator('[data-a=full]').count();sv.lst='';await g.click('[data-a=reload]');await g.wait_for_function("PT.st==='ok'");ok('📸 승인은 됐는데 목록만 막힌 폰: 승인 문제라고 안 하고 정확히 알려 줌 · 풀리면 [다시]로 바로 됨 · 사진 그대로','승인은 그대로인데' in t and n==0 and await g.evaluate("Q.length")==1 and len(g.nav)==1,(t,n,g.nav))
            sv.lst=401;sv.dev['UIDtest99ZZ']['ok']=False;await g.evaluate("load(true)");await g.wait_for_function("PT.st!=='ok'");ok('📸 정말 승인이 풀린 폰은 예전처럼 승인 확인으로',await g.evaluate("PT.st")=='auth' and await g.locator('[data-a=full]').count()==1);await g.context.close()
        async def oldtok():
            sv=SV(read='old');g=await op(sv,LOGIN,'index.html');await seen(g);ok('낡은 로그인 표 때문에 거절되면 새로 받아 한 번 더 물어봄 (승인 화면 안 뜸)',await gate(g)=='' and sv.tk==2 and await ls(g,'sbok')=='1',(await gate(g),sv.tk));await g.context.close()
        async def whyt():
            sv=SV(tok='bad',dev={});g=await op(sv,LOGIN,'index.html');await seen(g);t=await g.inner_text('#gWhy');ok('승인 화면에 까닭과 전에 쓰던 번호: 서버가 로그인을 안 받음','ST99ZZ' in t and 'TOKEN_EXPIRED' in t,t)
            await g.reload();await seen(g);ok('새로고침해도 까닭이 남고 번호는 그대로','ST99ZZ' in await g.inner_text('#gWhy') and sv.up==1,sv.up);sv.dev['UIDnew0001']={'name':'김간호 폰','ok':True};await g.click('[data-act=gatecheck]');await g.wait_for_function("OKD&&!$('#gate').classList.contains('open')");ok('승인되면 까닭 기록을 지움',await ls(g,'sbwhy') is None);await g.context.close()
            sv=SV(dev={});g=await op(sv,"localStorage.setItem('sbok','1');",'index.html');await seen(g);t=await g.inner_text('#gWhy');ok('까닭: 로그인 기억만 없어짐','로그인 기억만 없어졌어요' in t,t);await g.context.close()
            sv=SV(dev={});g=await op(sv,'','index.html');await seen(g);t=await g.inner_text('#gWhy');ok('까닭: 처음 열었거나 다른 앱·기록 삭제','로그인 기억이 없었어요' in t,t);await g.context.close()
        async def nosave():
            sv=SV(dev={});g=await op(sv,"Storage.prototype.setItem=()=>{throw new DOMException('x','QuotaExceededError')};",'index.html');await seen(g);t=await gate(g);ok('저장이 막힌 브라우저: 번호를 새로 만들지 않고 알려 줌','저장이 막혀 있어요' in t and '승인 요청' not in t and sv.up==0,(t,sv.up));await g.context.close()
            sv=SV(dev={});g=await op(sv,"{let k=1e6,i=0;while(k>1)try{localStorage.setItem('cc:x'+i++,'x'.repeat(k))}catch(e){k=k/2|0}}",'index.html');await seen(g);t=await gate(g);ok('목록 기억으로 꽉 찬 것이면 비우고 그대로 진행','승인된 기기만' in t and json.loads(await ls(g,'sbauth'))['uid']=='UIDnew0001',t);await g.context.close()
        async def camcut():
            s5=SV(tok='cut');g=await op(s5,LOGIN,'cam.html');await g.wait_for_function("typeof showPick==='function'");await g.evaluate("showPick()");await g.wait_for_function("PT.st==='err'||PT.st==='auth'&&!PT.p");x=json.loads(await ls(g,'sbauth')).get('rt');ok('📸 로그인 답이 잘려도 사진 앱이 승인 정보를 안 지움',x=='R' and g.url.endswith('cam.html') and s5.up==0,(x,g.url));await g.context.close()
        async def camedu():
            s6=SV();g=await op(s6,LOGIN+"localStorage.setItem('roomCode','songpa-baro-care-edu');",'cam.html');await seen(g);await g.wait_for_timeout(700);ok('📸 연습 방에서는 케어 노트에 머묾 (두 화면이 서로 떠넘기지 않고, 나중에 새로고침해도 사진 화면으로 튀지 않음)',g.url.endswith('/index.html') and len(g.nav)<=2,(g.url,g.nav));await g.context.close()
        async def mj():
            sv=SV(tok='cut');g=await op(sv,LOGIN,'munjin.html?staff=1')
            for _ in range(60):
                if sv.tk: break
                await g.wait_for_timeout(200)
            await g.wait_for_timeout(700);x=json.loads(await ls(g,'sbauth')).get('rt');ok('문진 접수 창도 로그인 답이 잘려도 승인 정보를 안 지움',x=='R' and sv.up==0,(x,sv.up));await g.context.close()
        async def mjcut():
            sv=SV(read='abort');g=await op(sv,LOGIN,'munjin.html?staff=1');await g.wait_for_function("$('#app').textContent.trim().length>5");t=await g.evaluate("$('#app').textContent");ok('문진 접수 창: 못 읽었으면 "승인을 받아 달라"가 아니라 "인터넷을 확인해 달라"','인터넷 연결을 확인' in t and '승인을 받은 뒤' not in t,t);await g.context.close()
        async def bad():
            sv=SV(tok='bad',dev={});g=await op(sv,LOGIN,'index.html');await seen(g);t=await gate(g);ok('로그인이 정말 못 쓰게 된 것(서버가 만료라고 답함)은 새 코드로 승인 요청','승인된 기기만' in t and sv.up==1,(t,sv.up));await g.context.close()
        J=[deny(),oldtok(),whyt(),nosave(),lost('승인 기록 읽다가 끊김',read='abort'),lost('서버가 잠깐 바쁨(503)',read=503),lost('로그인 답이 잘림',tok='cut'),first(),using(),cut('서버가 연결을 끊는 순간 인터넷까지 안 됨: 돌아오면 다시 확인하고 실시간도 다시 이어짐',True),cut('서버가 연결을 끊는 순간 인터넷까지 안 됨: 승인이 풀린 기기면 돌아오는 대로 막음',False),revoked('승인이 풀린 기기',dev={"UIDtest99ZZ":{"name":"김간호 폰","ok":False}}),revoked('기기 목록에서 지운 기기',dev={}),denied(),fresh(),two(),cam('📸 승인 기억만 없어진 폰: 확인하고 사진 화면으로 바로 돌아옴 (방 전체를 안 읽음)',NOOK,SV()),cam('📸 처음 쓰는 폰: 승인되면 저절로 사진 화면으로',NOOK,SV(dev={}),appr),cam('📸 사진 앱에서 승인을 확인하지 못해 [승인 확인하기]를 눌러도 되돌아오고 찍은 사진도 그대로',LOGIN,SV(lst=401,read=401),full,1),camcut(),camedu(),mj(),mjcut(),bad()]
        async def one(f):
            try: await f
            except Exception as e: ok('시험이 중간에 멈춤',False,(f.__qualname__.split('.')[-1],repr(e)[:300]))
        for i in range(0,len(J),5): await asyncio.gather(*[one(f) for f in J[i:i+5]])
        await b.close()
    print('\n'.join(OUT));f=[x for x in OUT if x.startswith('FAIL')];print(f'{len(OUT)-len(f)}/{len(OUT)} 통과');print('errors',errs);sys.exit(1 if f or errs else 0)
asyncio.run(main())
