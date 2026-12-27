# 처치표 실시간 공유: 한 기기가 바꾼 처치가 다른 기기에 실시간으로 보이고, 동시에 고쳐도 사라지지 않는지
# tk_t.py와 달리 가짜 서버가 바뀐 부분을 실시간(SSE put/patch)으로 모든 기기에 밀어줍니다.
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행 · 옵션 --noetag
import json,re,asyncio,hashlib,sys,random,time
from playwright.async_api import async_playwright
ETAG='--noetag' not in sys.argv
ROOM='/rooms/songpa-baro-care'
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
def setp(path,v):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]:
        if isinstance(o,list): o=o[int(k)];continue
        if not isinstance(o.get(k),(dict,list)): o[k]={}
        o=o[k]
    lk=ks[-1]
    if isinstance(o,list):
        i=int(lk)
        if v is None:
            if i<len(o): o[i]=None
        else:
            while len(o)<=i: o.append(None)
            o[i]=v
    elif v is None: o.pop(lk,None)
    else: o[lk]=v
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
PGS=[];QS=[];PUTS=[];LAG=set()
INIT="""(()=>{const L=window.__ES=[];
 class FES{constructor(u){window.__esN=(window.__esN||0)+1;this.url=u;this.readyState=0;this.L={};L.push(this);setTimeout(async()=>{const d=await window.__esInit(u);this.readyState=1;if(this.onopen)this.onopen();this._f('put',{path:'/',data:d})},50)}
  addEventListener(t,f){(this.L[t]=this.L[t]||[]).push(f)}_f(t,d){(this.L[t]||[]).forEach(f=>f({data:JSON.stringify(d)}))}close(){this.readyState=2;const i=L.indexOf(this);if(i>=0)L.splice(i,1)}}
 window.EventSource=FES;window.__esKill=()=>L.forEach(e=>e.dead=true);/* 지금 연결이 말없이 죽음: 이 연결로는 앞으로 아무것도 안 옴 */
 window.__esPush=(t,d)=>L.forEach(e=>{if(e.readyState===1&&!e.dead)e._f(t,d)})})()"""
def push(typ,path,data):
    # 실제 Firebase처럼: 바뀐 부분만, 모든 기기(쓴 기기 포함)에, 기기마다 순서대로·조금씩 늦게
    if not path.startswith(ROOM): return
    rel=path[len(ROOM):] or '/'
    for q in QS: q.put_nowait((typ,{"path":rel,"data":data},time.time()))
async def pump(pg,q):
    while True:
        typ,d,t0=await q.get()
        await asyncio.sleep(random.uniform(0.03,0.4))
        if LAG and PGS and pg is PGS[0] and '/h1' in d['path']: await asyncio.sleep(max(0,t0+3-time.time()))  # 실시간 신호가 저장 3초 뒤에 되돌아오는 와이파이
        try: await pg.evaluate("([t,d])=>window.__esPush(t,d)",[typ,d])
        except Exception: pass
OFF=set();SLOW=set()
async def handle(route,who=0):
    r=route.request;u=r.url
    if who in OFF and r.method!='GET' and 'firebasedatabase' in u: return await route.abort()
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1).replace('%20',' ');hd=r.headers
    await asyncio.sleep(random.uniform(0.05,0.3))
    if r.method=='GET':
        v=get(path);h=dict(H)
        if ETAG and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
        return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
    body=r.post_data
    if r.method=='PUT' and hd.get('if-match') and 'print=silent' in r.url:  # 실제 서버가 거절하는 조합 (HTTP 400)
        return await route.fulfill(status=400,headers=H,content_type='application/json',body='{ "error" : "Mixing \'shallow\' querying parameters or \'print=silent\' and conditional requests is not allowed" }')
    if ETAG and r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,headers=H,json=get(path))
    v=json.loads(body) if body else None
    if r.method=='PUT': PUTS.append(path)
    if r.method=='PATCH':
        for k,x in (v or {}).items(): setp(path+'/'+k,x)
        push('patch',path,v)
    else:
        setp(path,v if r.method!='DELETE' else None);push('put',path,v if r.method!='DELETE' else None)
    if who in SLOW: await asyncio.sleep(1.5)  # 저장은 됐는데 응답이 늦게 오는 와이파이
    return await route.fulfill(headers=H,json=v)
def esinit(src,u):
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    return get(m.group(1)) if m else None
def tasks():
    L=get(ROOM+'/care_patients/h1/tasks') or []
    return [x for x in (L if isinstance(L,list) else L.values()) if x]
async def main():
    now=0
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","room":"1","chartNo":"1","species":"dog","category":"입원","tasks":[]},"h2":{"id":"h2","name":"쿠키","room":"2","chartNo":"2","species":"dog","category":"입원"}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];bad=[]
        for i in range(2):
            ctx=await b.new_context();await ctx.add_init_script(INIT);await ctx.expose_binding('__esInit',esinit)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'^https://'),(lambda w:(lambda rt:handle(rt,w)))(i))
            q=asyncio.Queue();QS.append(q);asyncio.ensure_future(pump(pg,q))
            await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500);PGS.append(pg)
        A,B=PGS
        add="""(n)=>{const p=S.p.care.find(x=>x.id==='h1');(p.tasks=p.tasks||[]).push({id:'t'+n,name:n,every:4,due:Date.now()-60000});save('care');render()}"""
        done="""(n)=>{const p=S.p.care.find(x=>x.id==='h1');const t=(p.tasks||[]).find(x=>x.name===n);if(!t)return 'none';const d=t.due;tDone(p,t.id);return d}"""
        off="""(n)=>{const p=S.p.care.find(x=>x.id==='h1');const t=(p.tasks||[]).find(x=>x.name===n);if(!t)return 'none';t.off=true;save('care');render()}"""
        view="""()=>{const p=S.p.care.find(x=>x.id==='h1');return (p.tasks||[]).filter(Boolean).map(t=>({n:t.name,due:t.due,off:!!t.off,h:(t.h||[]).length}))}"""
        def chk(lbl,cond):
            print(('OK ' if cond else 'BAD'),lbl)
            if not cond: bad.append(lbl)
        async def both(ms=3000):
            await A.wait_for_timeout(ms)
            return await A.evaluate(view),await B.evaluate(view)
        # 1) A가 추가 → B에 실시간으로 보임 (새로고침 없이)
        await A.evaluate(add,'수액 확인');va,vb=await both()
        chk('1 A 추가 → B에 보임',any(x['n']=='수액 확인' for x in vb))
        # 2) B가 완료 → A에 완료(다음 시각·기록) 보임
        d0=await B.evaluate(done,'수액 확인');va,vb=await both()
        ta=[x for x in va if x['n']=='수액 확인'];tb=[x for x in vb if x['n']=='수액 확인']
        print('  d0',d0,'A',ta,'B',tb,'srv',[(x['due'],len(x.get('h') or [])) for x in tasks() if x['name']=='수액 확인'])
        chk('2 B 완료 → A에 완료 보임',ta and tb and ta[0]['h']==1 and ta[0]['due']==tb[0]['due'] and ta[0]['due']!=d0 and d0!='none')
        # 3) 동시에: A는 처치 추가, B는 기존 처치 완료
        await asyncio.gather(A.evaluate(add,'바이탈 측정'),B.evaluate(add,'약 투여'))
        await both(2500)
        await asyncio.gather(A.evaluate(done,'바이탈 측정'),B.evaluate(done,'약 투여'),A.evaluate(add,'체온 측정'))
        va,vb=await both(4000)
        for nm in ['바이탈 측정','약 투여','체온 측정','수액 확인']:
            sa=[x for x in va if x['n']==nm];sb=[x for x in vb if x['n']==nm];sd=[x for x in tasks() if x['name']==nm]
            chk(f'3 {nm}: 서버·A·B 모두 있음',bool(sa and sb and sd))
        for nm in ['바이탈 측정','약 투여']:
            sa=[x for x in va if x['n']==nm];sb=[x for x in vb if x['n']==nm];sd=[x for x in tasks() if x['name']==nm]
            chk(f'3 {nm}: 완료 기록이 서버·A·B 같음',bool(sa and sb and sd) and sa[0]['h']==sb[0]['h']==len(sd[0].get('h') or [])==1 and sa[0]['due']==sb[0]['due']==sd[0]['due'])
        # 4) 같은 처치를 A가 완료, 거의 동시에 B가 다른 처치 끔(삭제)
        await asyncio.gather(A.evaluate(done,'체온 측정'),B.evaluate(off,'수액 확인'))
        va,vb=await both(4000)
        chk('4 끈 처치가 A·B·서버 모두 꺼짐',all(x['off'] for x in va+vb if x['n']=='수액 확인') and all(x.get('off') for x in tasks() if x['name']=='수액 확인'))
        chk('4 체온 측정 완료가 A·B 모두 보임',all(x['h']==1 for x in va+vb if x['n']=='체온 측정'))
        # 5) 연달아 빠르게 (한 기기가 저장 중일 때 다른 기기 변경이 들어오는 경우)
        for i in range(5):
            await asyncio.gather(A.evaluate(add,f'A{i}'),B.evaluate(add,f'B{i}'))
            await A.wait_for_function("(n)=>S.p.care.find(x=>x.id==='h1').tasks.some(t=>t&&t.name===n)",arg=f'B{i}',timeout=8000)
            await B.wait_for_function("(n)=>S.p.care.find(x=>x.id==='h1').tasks.some(t=>t&&t.name===n)",arg=f'A{i}',timeout=8000)
            await asyncio.gather(B.evaluate(done,f'A{i}'),A.evaluate(done,f'B{i}'))
            await A.wait_for_timeout(150)
        va,vb=await both(6000)
        srv={x['name']:x for x in tasks()}
        for i in range(5):
            for nm in [f'A{i}',f'B{i}']:
                sa=[x for x in va if x['n']==nm];sb=[x for x in vb if x['n']==nm];sd=srv.get(nm)
                chk(f'5 {nm}: 서버·A·B 있음, 완료 1회, 다음 시각 같음',bool(sa and sb and sd) and sa[0]['h']==sb[0]['h']==len(sd.get('h') or [])==1 and sa[0]['due']==sb[0]['due']==sd['due'])
        # 화면(처치표 글자)에도 반영되는지: B의 처치 창을 열어 두고 A가 추가
        await B.evaluate("()=>{tkOpen('h1');S.tkTab='plan';tkRender()}");await A.evaluate(add,'산책 처치');await A.wait_for_timeout(3000)
        txt=await B.evaluate("()=>document.querySelector('#tk').innerText")
        chk('6 B 처치 창이 열린 채로 A 추가 → B 창에 보임','산책 처치' in txt)

        # 7) 쉬었다 켠 기기: 연결이 죽어 있어 다른 기기의 완료를 못 받았어도, 화면을 다시 켜면 곧바로 최신으로
        await A.evaluate("()=>{window.__esKill()}")
        await B.evaluate(add,'쉼 처치');await B.wait_for_timeout(2500)
        await B.evaluate(done,'쉼 처치');await B.wait_for_timeout(2500)
        stale=await A.evaluate(view)
        chk('7 (준비) 죽은 연결의 A는 아직 모름',not any(x['n']=='쉼 처치' and x['h']==1 for x in stale))
        n0=await A.evaluate("()=>{RVMIN=300;Q.lastEv=Date.now()-60000;return window.__esN}")
        await A.evaluate("()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}")
        await A.wait_for_timeout(600)
        await A.evaluate("()=>{Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}")
        await A.wait_for_timeout(6000)
        va=await A.evaluate(view)
        chk('7 화면을 다시 켜면 A에 B의 완료가 보임',any(x['n']=='쉼 처치' and x['h']==1 for x in va))
        chk('7 죽은 연결은 새로 맺음',await A.evaluate("()=>window.__esN")==n0+1)
        # 7-2) 연결이 살아 있으면 쉬었다 켜도 방 전체를 다시 받지 않음 (방금 신호가 왔던 PC / 신호가 오래돼 작은 신호로 확인하는 경우)
        for lbl,ago in [('방금 신호',5000),('오래된 신호',60000)]:
            n1=await B.evaluate("(ago)=>{RVMIN=300;Q.lastEv=Date.now()-ago;Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'));return window.__esN}",ago)
            await B.wait_for_timeout(600)
            await B.evaluate("()=>{Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}")
            await B.wait_for_timeout(4000)
            chk('7-2 살아 있는 연결은 그대로 씀 ('+lbl+')',await B.evaluate("()=>window.__esN")==n1)
        # 8) 전송이 실패한 채 앱을 닫았다 다시 열어도 처치 완료가 사라지지 않음
        OFF.add(1)
        await B.evaluate(add,'끊김 처치');await B.wait_for_timeout(1500)
        await B.evaluate(done,'끊김 처치');await B.wait_for_timeout(2500)
        chk('8 (준비) 서버에는 아직 없음',not any(x['name']=='끊김 처치' for x in tasks()))
        await B.reload(wait_until='domcontentloaded')
        OFF.discard(1)
        await B.wait_for_timeout(9000)
        sv=[x for x in tasks() if x['name']=='끊김 처치']
        chk('8 다시 연 뒤 서버에 처치와 완료 기록이 올라감',bool(sv) and len(sv[0].get('h') or [])==1)
        vb=await B.evaluate(view)
        chk('8 B 화면에도 완료로 보임',any(x['n']=='끊김 처치' and x['h']==1 for x in vb))
        # 9) 사진 속 상황: 예정(20분 뒤)보다 일찍 4개를 연달아 완료 → 다른 기기에도 완료 기록 4건·다음 시각이 같게 보임
        # 예정은 22분 뒤 · 단 자정을 넘기지 않게(오늘 23:59:30까지): 일찍 완료한 기록은 예정 날짜로 적혀서, 예정이 '내일'이면 '오늘 한 처치'(tkToday)에 안 보여요(앱이 원래 그래요)
        # → 자정 직전 22분 사이에 이 테스트가 돌면 아래 9번이 깨졌어요(12/27 main: 23:50 UTC에 돌아 B·A가 0건)
        addB="""(n)=>{const p=S.p.care.find(x=>x.id==='h1'),eod=new Date();eod.setHours(23,59,30,0);(p.tasks=p.tasks||[]).push({id:'e'+n,name:n,every:12,due:Math.min(Date.now()+22*60000,eod.getTime())});save('care');render()}"""
        for nm in ['파모티딘','트라마돌','아목시실린','엔로플록사신']: await A.evaluate(addB,nm)
        await A.wait_for_timeout(4000)
        for nm in ['파모티딘','트라마돌','아목시실린','엔로플록사신']:
            await B.evaluate(done,nm);await B.wait_for_timeout(150)
        await B.wait_for_timeout(6000)
        cnt="()=>({n:tkToday(S.p.care.find(x=>x.id==='h1')).length,e:tkToday(S.p.care.find(x=>x.id==='h1')).filter(l=>/파모티딘|트라마돌|아목시실린|엔로플록사신/.test(l.text)).length,g:(S.p.care.find(x=>x.id==='h1').logs||[]).filter(l=>l&&/파모티딘|트라마돌|아목시실린|엔로플록사신/.test(l.text||'')&&/^✓/.test(l.text)).length,due:(S.p.care.find(x=>x.id==='h1').tasks||[]).filter(t=>/파모티딘|트라마돌|아목시실린|엔로플록사신/.test(t.name)).map(t=>t.due-Date.now()>3600000).every(x=>x)})"
        ca,cb=await A.evaluate(cnt),await B.evaluate(cnt)
        L9=get(ROOM+'/care_patients/h1/logs') or []
        n9=len([x for x in (L9 if isinstance(L9,list) else L9.values()) if x and re.search('파모티딘|트라마돌|아목시실린|엔로플록사신',x.get('text','')) and x['text'].startswith('✓')])
        print('  9 완료 기록: B',cb,'A',ca,'서버',n9)
        chk('9 일찍 4개 완료: B·A·서버 완료 기록이 모두 4건',cb['e']==4 and ca['e']==4 and n9==4)
        chk('9 케어 기록(날짜와 상관없이 셈)에도 A·B 모두 4건',cb['g']==4 and ca['g']==4)
        chk('9 완료한 처치의 다음 시각이 A에서도 한참 뒤로 바뀜',ca['due'])
        # 10) 쿠키 상황: 처치·기록 키가 아예 없던 환축에 처치표를 처음 만들면(처치 4개+기록 1줄을 한 번에 저장) 다른 기기에도 보임
        mk="""()=>{const p=S.p.care.find(x=>x.id==='h2');p.tasks=[];['수액 확인','메트로니다졸','바이탈 HR','배변'].forEach((n,i)=>p.tasks.push({id:'k'+i,name:n,every:4,due:Date.now()+3600000}));p.logs=p.logs||[];p.logs.unshift({id:'k-l',d:todayStr(),time:'20:00',text:'처치표 만듦'});save('care');render()}"""
        await A.evaluate(mk);await A.wait_for_timeout(6000)
        c10="()=>{const p=S.p.care.find(x=>x.id==='h2');return {t:(p.tasks||[]).filter(Boolean).length,l:(p.logs||[]).length}}"
        ra,rb=await A.evaluate(c10),await B.evaluate(c10);Ls=get(ROOM+'/care_patients/h2/tasks') or []
        print('  10 처치 수: A',ra,'B',rb,'서버',len([x for x in (Ls if isinstance(Ls,list) else Ls.values()) if x]))
        chk('10 처치표 처음 만들기: B에도 처치 4개',rb['t']==4 and ra['t']==4)
        # 11) 내가 저장하는 순간에 들어온 다른 기기의 완료도 곧바로 보임 (예전엔 '저장 중 60초' 타이머가 남아 최대 1분 늦게 보여 같은 약을 또 줄 수 있었음)
        await B.evaluate(add,'겹침 처치');await both(3500);SLOW.add(0)
        await A.evaluate("""()=>{const p=S.p.care.find(x=>x.id==='h2');p.dx='구토';(p.logs=p.logs||[]).unshift({id:'l'+Date.now()+'mm',d:todayStr(),time:now(),text:'메모'});save('care')}""")
        await A.wait_for_timeout(150);await B.evaluate(done,'겹침 처치');await A.wait_for_timeout(9000);SLOW.discard(0)
        va=await A.evaluate(view);print('  11',[x for x in va if x['n']=='겹침 처치'])
        chk('11 내가 저장하는 순간 다른 기기가 완료해도 바로 보임 (1분 뒤가 아니라)',any(x['n']=='겹침 처치' and x['h']==1 for x in va))
        # 13) 내 저장이 실시간으로 늦게 되돌아와도: 방금 누른 완료가 화면에서 사라졌다 나타나지 않고, 그 사이 다른 기기의 변경도 보임
        await A.evaluate(add,'늦은 메아리');await both(3500);LAG.add(1)
        await A.evaluate("""()=>{const p=S.p.care.find(x=>x.id==='h1'),t=p.tasks.find(x=>x.name==='늦은 메아리');tDone(p,t.id);window.__gone=0;window.__iv=setInterval(()=>{const q=S.p.care.find(x=>x.id==='h1').tasks.find(x=>x&&x.name==='늦은 메아리');if(!(q&&(q.h||[]).length))window.__gone++},25)}""")
        setp(ROOM+'/care_patients/h2/dx','다른 기기가 고침');push('put',ROOM+'/care_patients/h2/dx','다른 기기가 고침')
        await A.wait_for_timeout(9500);LAG.clear()
        g=await A.evaluate("()=>{clearInterval(window.__iv);return [window.__gone,S.p.care.find(x=>x.id==='h2').dx]}");print('  13',g)
        chk('13 신호가 늦어도 방금 완료한 처치가 사라져 보이지 않음',g[0]==0);chk('13 그 사이 다른 기기의 변경도 보임',g[1]=='다른 기기가 고침')
        # 12) 기록 한 줄·처치 한 개는 그 칸만 저장 (목록 전체를 다시 쓰지 않음 → 켜진 모든 기기로 가는 양이 줄어듦)
        PUTS.clear();await A.evaluate(add,'한 칸 처치');await A.wait_for_timeout(2500);await A.evaluate(done,'한 칸 처치');await A.wait_for_timeout(3000)
        whole=[x for x in PUTS if re.search(r'/(tasks|logs)$',x)];slot=[x for x in PUTS if re.search(r'/(tasks|logs)/\d+$',x)]
        print('  12',PUTS)
        if ETAG: chk('12 처치 추가·완료가 한 칸씩만 저장됨',not whole and len(slot)==3)
        print('ETag' if ETAG else 'noETag','bad',len(bad))
        print('errors',errs+bad)
        await b.close()
asyncio.run(main())
