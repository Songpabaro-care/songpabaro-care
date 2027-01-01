# 느린 와이파이(저장한 것이 실시간으로 몇 초 늦게 되돌아옴)에서 방금 누른 ✓·완료가 사라지지 않는지, 두 기기가 같은 약을 고쳐도 둘 다 남는지
# python3 -m http.server 8123 (저장소 폴더) 후 실행 · 다른 주소의 앱으로 확인: APP=http://… · 일부만: python3 tests/lagsync_t.py 연달아 끄기
import json,re,asyncio,hashlib,random,time,sys,os
from playwright.async_api import async_playwright
APP=os.environ.get('APP','http://localhost:8123/index.html');ROOM='/rooms/songpa-baro-care';C1=ROOM+'/care_patients/h1';C2=ROOM+'/care_patients/h2'
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"};OUT=[]
INIT="""(()=>{const L=window.__ES=[];
 class FES{constructor(u){this.url=u;this.readyState=0;this.L={};L.push(this);setTimeout(async()=>{const d=await window.__esInit(u);if(this.readyState===2)return;this.readyState=1;if(this.onopen)this.onopen();this._f('put',{path:'/',data:d})},50)}
  addEventListener(t,f){(this.L[t]=this.L[t]||[]).push(f)}_f(t,d){(this.L[t]||[]).forEach(f=>f({data:JSON.stringify(d)}))}close(){this.readyState=2;const i=L.indexOf(this);if(i>=0)L.splice(i,1)}}
 window.EventSource=FES;window.__esPush=(t,d)=>L.slice().forEach(e=>{if(e.readyState===1)e._f(t,d)})})()"""
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
class World:
    """가짜 방 하나 + 기기 여러 대 · lag[기기]=실시간 신호가 늦는 초 · lose[기기]=처치 저장은 됐는데 답이 안 오는 횟수"""
    def __init__(s,b,etag=True): s.b=b;s.etag=etag;s.DB={"rooms":{"songpa-baro-care":s.room()}};s.Q=[];s.lag={};s.slow={};s.lose={};s.down=set();s.mid=None;s.noif=[];s.block='';s.pg=[];s.errs=[];s.dl=[];s.tk=[]
    def room(s):
        s.due=due=int(time.time()*1000)-5*60000;T=lambda i,n:{"id":i,"name":n,"every":12,"due":due,"c":due-3600000,"rx":{"n":n.split(' ')[0],"d":20,"f":"BID"}}
        return {"care_patients":{"h1":{"id":"h1","name":"초코","room":"1","chartNo":"1","species":"dog","category":"입원","bw":"5","tasks":[T("ta","세파졸린 IV 1mL (20mg/kg BID)"),T("tb","트라마돌 IV 0.2mL (2mg/kg BID)"),T("tc","파모티딘 IV 0.5mL (1mg/kg BID)")],"logs":[{"id":"l%d"%(due-7200000),"time":"08:00","d":time.strftime('%Y-%m-%d'),"text":"메모 · 시작"}]},
          "h2":{"id":"h2","name":"나비","room":"2","chartNo":"2","species":"cat","category":"입원"}},"checkup_patients":{"k1":{"id":"k1","name":"두부","chartNo":"9","species":"dog","soap":{"s":"","o":"","a":"","p":""}}}}
    def get(s,path):
        o=s.DB
        for k in [x for x in path.split('/') if x]:
            if isinstance(o,list):
                k=int(k)
                if k>=len(o): return None
                o=o[k];continue
            if not isinstance(o,dict) or k not in o: return None
            o=o[k]
        return o
    def setp(s,path,v):
        ks=[x for x in path.split('/') if x];o=s.DB
        for k in ks[:-1]:
            if isinstance(o,list): o=o[int(k)];continue
            if not isinstance(o.get(k),(dict,list)): o[k]={}
            o=o[k]
        lk=ks[-1]
        if isinstance(o,list):
            i=int(lk)
            while len(o)<=i: o.append(None)
            o[i]=v
        elif v is None: o.pop(lk,None)
        else: o[lk]=v
    def push(s,typ,path,data):
        if path.startswith(ROOM):
            for q in s.Q: q.put_nowait((typ,{"path":path[len(ROOM):] or '/',"data":json.loads(json.dumps(data))},time.time()))
    def write(s,path,v): s.setp(path,v);s.push('put',path,v)  # 다른 기기가 서버에 쓴 것
    async def pump(s,pg,q,i):
        while True:
            typ,d,t0=await q.get();await asyncio.sleep(max(random.uniform(.03,.12),t0+s.lag.get(i,0)-time.time()))
            try: await pg.evaluate("([t,d])=>window.__esPush(t,d)",[typ,d])
            except Exception: pass
    async def handle(s,route,who):
        r=route.request;u=r.url
        if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest%d"%who,"idToken":"T","refreshToken":"R","expiresIn":"3600"})
        if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest%d"%who,"id_token":"T","refresh_token":"R","expires_in":"3600"})
        m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
        if not m: return await route.abort()
        path=m.group(1).replace('%20',' ');hd=r.headers;await asyncio.sleep(random.uniform(.04,.12))
        if who in s.down or (s.block and (hd.get('if-match') or (s.block=='전부' and hd.get('x-firebase-etag')))): return await route.abort()  # block: 조건부 저장을 막는 망
        if r.method=='GET':
            v=json.loads(json.dumps(s.get(path)));h=dict(H)
            if s.mid and who==0 and '/tasks' in path: f=s.mid;s.mid=None;f()  # 기기 0이 읽고 나서 쓰기 전, 그 사이에 다른 기기가 저장
            if s.etag and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
            return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
        if r.method=='PUT' and '/tasks' in path and not hd.get('if-match'): s.noif.append(path)
        body=r.post_data;sl=s.slow.get(who);lo=s.lose.get(who,0)>0 and '/tasks' in path
        if lo: s.lose[who]-=1
        if r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(s.get(path)): return await route.fulfill(status=412,headers=H,json=s.get(path))
        v=json.loads(body) if body else None
        if r.method=='PATCH':
            for k,x in (v or {}).items(): s.setp(path+'/'+k,x)
            s.push('patch',path,v)
        else: s.setp(path,v if r.method!='DELETE' else None);s.push('put',path,v if r.method!='DELETE' else None)
        if sl: await asyncio.sleep(sl)
        if lo: return await route.abort()
        return await route.fulfill(headers=H,json=v)
    def esinit(s,src,u):
        m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u);return s.get(m.group(1)) if m else None
    async def open(s,n):
        nm=["처치 태블릿","진료실 PC"];s.DB["admins"]={"UIDtest%d"%i:True for i in range(n)};s.DB["devices"]={"UIDtest%d"%i:{"name":nm[i],"ok":True} for i in range(n)}
        for i in range(n):
            ctx=await s.b.new_context(viewport={"width":800,"height":1280},has_touch=True);await ctx.add_init_script(INIT);await ctx.expose_binding('__esInit',s.esinit)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:s.errs.append(str(e)));pg.on('dialog',lambda d:(s.dl.append(d.message),asyncio.ensure_future(d.accept())))
            await pg.route(re.compile(r'^https://'),(lambda w:(lambda rt:s.handle(rt,w)))(i));q=asyncio.Queue();s.Q.append(q);s.tk.append(asyncio.ensure_future(s.pump(pg,q,i)))
            await pg.goto(APP,wait_until='domcontentloaded',timeout=60000);s.pg.append(pg)
        for pg in s.pg: await pg.wait_for_function("()=>typeof S!=='undefined'&&S.live&&S.live.care&&(S.p.care||[]).length>0",timeout=40000)
        await s.pg[0].wait_for_timeout(500);return s.pg
    async def close(s):
        for t in s.tk: t.cancel()
        for pg in s.pg: await pg.context.close()
    def T(s,i): return next((t for t in (s.get(C1+'/tasks') or []) if t and t['id']==i),{})
# 다른 기기가 조금 전에 바꾼 것(내 저장이 되돌아오기 전에 도착해서, 그 순간 화면을 다시 그리게 됨)
async def before(w,p='h2/dx',v='다른 기기'): w.write(ROOM+'/care_patients/'+p,v);await asyncio.sleep(.35)
OPEN="()=>{tkOpen('h1');S.tkTab='do';S.tkSub='rx';tkRender()}"   # 넓은 화면의 큰 처치 창은 📋 처치표 만들기부터 열려서(12/27), ✅ 처치하기 → 약물 및 처치로 직접 가요
TICK="(i)=>{const e=document.querySelector(`#tk [data-act=tick][data-t=${i}]`);if(!e)return false;e.click();return true}"
ED="([i,f])=>{const p=find('care','h1'),t=p.tasks.find(x=>x.id===i);Object.assign(t,f);save('care');render()}"
# 25ms마다 보면서 있던 것이 없어지는 순간을 적음 (v=체크, D=완료 수)
WATCH="""()=>{const on={},t0=performance.now();window.__lost=[];window.__seq=[];window.__iv=setInterval(()=>{const p=find('care','h1');if(!p)return;const at=((performance.now()-t0)/1000).toFixed(1),n={};
 (p.tasks||[]).forEach(t=>{const d=(t.h||[]).length;n[t.id]=(d?'D'+d:'')+(t.pk&&t.pk.x===t.due?'v':'')||'-'});(p.logs||[]).forEach(l=>{n['기록 '+l.text.slice(0,9)]='-'});
 Object.keys(on).forEach(k=>{const a=on[k],b=n[k]||'없음';if(a===b)return;if(b==='없음'||(/v|D/.test(a)&&b==='-')||(/D/.test(a)&&!/D/.test(b)))window.__lost.push(`${k} ${a}→${b} ${at}초`);window.__seq.push(`${k}:${b}`)});Object.assign(on,n);Object.keys(on).forEach(k=>{if(!n[k])delete on[k]})},25)}"""
LOST="()=>window.__lost"
def ok(name,cond,info=''): OUT.append(('PASS ' if cond else 'FAIL ')+name+('' if cond else ' · '+str(info)[:300]))
async def wait(fn,sec):
    t0=time.time()
    while time.time()-t0<sec:
        if await fn(): return time.time()-t0
        await asyncio.sleep(.1)
    return None

async def 연달아(b,lag,gap,etag=True):
    w=World(b,etag);A,=await w.open(1);w.lag[0]=lag;await A.evaluate(OPEN);await A.evaluate(WATCH);nm=f'{lag}초 늦음·{gap/1000}초마다{"" if etag else "·조건부 저장 없음"}'
    for i in ('ta','tb','tc'): await A.evaluate(TICK,i);await A.wait_for_timeout(gap)
    await A.wait_for_timeout(int(lag*1000)+3500);L=await A.evaluate(LOST);ok(f'연달아 체크({nm}): ✓가 한 번도 안 사라짐',not L,L)
    ok(f'연달아 체크({nm}): 다 체크하면 완료 · 약마다 기록 1건',[len(w.T(i).get('h') or []) for i in ('ta','tb','tc')]==[1,1,1] and not any(w.T(i).get('pk') for i in ('ta','tb','tc')),[w.T(i) for i in ('ta','tb','tc')])
    ok(f'연달아 체크({nm}): 차트 기록 3줄, 생략 없음, 물음창 없음',len([l for l in w.get(C1+'/logs') if l and l['text'].startswith('✓')])==3 and not [l for l in w.get(C1+'/logs') if l and '생략' in l['text']] and not w.dl,w.get(C1+'/logs'))
    await fin(w)
async def 완료(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await A.evaluate(WATCH);await before(w)
    for i in ('ta','tb','tc'): await A.evaluate("(i)=>tDone(find('care','h1'),i)",i);await A.wait_for_timeout(1400)
    await A.wait_for_timeout(5500);L=await A.evaluate(LOST);ok('완료를 연달아(3초 늦음): 완료·기록 줄이 안 사라짐',not L,L)
    ok('완료를 연달아: 서버에 1건씩',[len(w.T(i).get('h') or []) for i in ('ta','tb','tc')]==[1,1,1]);await fin(w)
async def 끄기(b,lag):
    w=World(b);A,=await w.open(1);w.lag[0]=lag;await A.evaluate(OPEN);await A.evaluate(TICK,'ta');await A.wait_for_timeout(900);await A.evaluate(TICK,'tb');await A.wait_for_timeout(900);await A.evaluate(TICK,'tb')
    await A.evaluate("()=>{window.__re=0;window.__a=0;window.__iv=setInterval(()=>{const T=find('care','h1').tasks;if(T.find(t=>t.id==='tb').pk)window.__re++;if(!T.find(t=>t.id==='ta').pk)window.__a++},25)}")
    await A.wait_for_timeout(int(lag*1000)+3200);r=await A.evaluate("()=>[window.__re,window.__a]");ok(f'체크했다 바로 끄기({lag}초 늦음): 끈 ✓가 다시 켜지지 않음',r[0]==0,r);ok(f'체크했다 바로 끄기({lag}초 늦음): 다른 ✓는 그대로',r[1]==0 and w.T('ta').get('pk') and not w.T('tb').get('pk'),[r,w.T('ta'),w.T('tb')]);await fin(w)
async def 다시연결(b):
    w=World(b);A,=await w.open(1);w.lag[0]=60;await A.evaluate(OPEN);await A.evaluate(TICK,'ta');await A.wait_for_timeout(700);await A.evaluate(TICK,'tb');await A.wait_for_timeout(700);await A.evaluate(TICK,'tb');await A.wait_for_timeout(1000)
    w.setp(C2+'/dx','다른 기기가 고침');await A.evaluate("()=>rsReopen()");t=await wait(lambda:A.evaluate("()=>find('care','h2').dx==='다른 기기가 고침'"),12)
    ok('신호가 오기 전에 다시 연결: 다른 기기의 변경이 바로 보임',t is not None and t<4,t);s=await A.evaluate("()=>[find('care','h1').tasks.map(t=>t.pk?1:0).join(''),(MY.care_patients||[]).length]");ok('다시 연결한 뒤 ✓도 맞고, 기다리는 표시가 안 남음',s==['100',0],s);await fin(w)
async def 용량(b):
    w=World(b);A,B=await w.open(2);w.lag[1]=3;await A.evaluate(OPEN);await A.evaluate(TICK,'ta');await A.wait_for_timeout(900)
    await B.evaluate(ED,['ta',{"name":"세파졸린 IV 1.2mL (24mg/kg BID)","rx":{"n":"세파졸린","d":24,"f":"BID"}}]);await B.wait_for_timeout(5000);t=w.T('ta')
    ok('체크 직후 다른 기기가 용량을 고침: 서버의 ✓가 남음',bool(t.get('pk')),t);ok('체크 직후 다른 기기가 용량을 고침: 고친 용량도 남음','1.2mL' in t['name'] and t['rx']['d']==24,t)
    v=[await x.evaluate("()=>{const t=find('care','h1').tasks.find(x=>x.id==='ta');return [!!t.pk,/1\\.2mL/.test(t.name)]}") for x in (A,B)];ok('두 기기 화면도 같음',v==[[True,True],[True,True]],v);await fin(w)
async def 되돌아감(b):
    w=World(b);A,B=await w.open(2);w.lag[0]=3;await A.evaluate(OPEN);await B.evaluate(ED,['ta',{"name":"세파졸린 IV 1.2mL (24mg/kg BID)","rx":{"n":"세파졸린","d":24,"f":"BID"}}]);await B.wait_for_timeout(900)
    await A.evaluate(TICK,'ta');await A.wait_for_timeout(5000);t=w.T('ta');ok('고친 용량을 아직 못 받은 기기가 체크: 용량이 옛 용량으로 안 돌아감','1.2mL' in t['name'] and t['rx']['d']==24 and bool(t.get('pk')),t);await fin(w)
async def 나눠서(b):
    w=World(b);A,B=await w.open(2);w.lag={0:1.5,1:1.5}
    for x in (A,B): await x.evaluate(OPEN)
    await asyncio.gather(A.evaluate(TICK,'ta'),B.evaluate(TICK,'tb'));await A.wait_for_timeout(700);await B.evaluate(TICK,'tc');await A.wait_for_timeout(5000);BT="()=>[...document.querySelectorAll('#tk [data-act=setdone]')].map(e=>e.textContent)"
    bt=[await A.evaluate(BT),await B.evaluate(BT)];ok('두 기기가 나눠서 체크: 양쪽에 "완료로 기록하기" 버튼',all(any('3개 모두 체크했어요' in x for x in y) for y in bt) and not any('안 함' in x for y in bt for x in y),bt)
    ok('두 기기가 나눠서 체크: 저절로 두 번 기록하지 않음',[len(w.T(i).get('h') or []) for i in ('ta','tb','tc')]==[0,0,0])
    await A.evaluate("()=>document.querySelector('#tk [data-act=setdone]').click()");await A.wait_for_timeout(4500);h=[w.T(i).get('h') or [] for i in ('ta','tb','tc')]
    ok('버튼 한 번: 약마다 정확히 1건, 생략 없음, 물음창 없음',[len(x) for x in h]==[1,1,1] and not any(y.get('skip') for x in h for y in x) and not w.dl,[h,w.dl]);v=await B.evaluate("()=>find('care','h1').tasks.map(t=>(t.h||[]).length)");ok('다른 기기에도 완료로 보임',v==[1,1,1],v);await fin(w)
async def 되돌린카드(b):
    w=World(b);A,=await w.open(1);c=json.loads(json.dumps(w.get(C1)));w.write(C1,None);g=await wait(lambda:A.evaluate("()=>!find('care','h1')"),6);w.write(C1,c);bk=await wait(lambda:A.evaluate("()=>!!find('care','h1')"),6)
    await A.wait_for_timeout(300);await A.evaluate("()=>tDone(find('care','h1'),'ta')");await A.wait_for_timeout(2500);ok('퇴원했다 되돌린 카드(같은 번호): 켜져 있던 기기의 완료가 서버에 올라감',g is not None and bk is not None and len(w.T('ta').get('h') or [])==1,[g,bk,w.T('ta')]);await fin(w)
async def 새것(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await A.evaluate(WATCH);await before(w)
    await A.evaluate("()=>{const p=find('care','h1');tAddOne(p,'메로페넴 IV 0.4mL (20mg/kg TID)',8,Date.now()-60000);p.tasks[p.tasks.length-1].id='tn';save('care');render()}");await A.wait_for_timeout(1300);await A.evaluate("()=>tDone(find('care','h1'),'ta')");await A.wait_for_timeout(1300)
    await before(w,v='또 고침');await A.evaluate("()=>{const p=find('care','h1');p.dx='췌장염';save('care')}");await A.wait_for_timeout(200);await A.evaluate("()=>{window.__dx=0;setInterval(()=>{if(find('care','h1').dx!=='췌장염')window.__dx++},25)}");await A.wait_for_timeout(5500)
    L=await A.evaluate(LOST);ok('새 처치를 넣고 바로 다른 처치 완료: 새 처치·완료가 안 사라짐',not L,L);ok('병명 같은 카드 칸도 옛 값으로 안 돌아감',await A.evaluate("()=>window.__dx")==0);await fin(w)
async def 지움(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await before(w);await A.evaluate("()=>{const p=find('care','h1');p.tasks=p.tasks.filter(t=>t.id!=='tc');p.logs=p.logs.filter(l=>!/시작/.test(l.text));save('care');render()}");await A.wait_for_timeout(1300)
    await A.evaluate("()=>{window.__b=0;setInterval(()=>{const p=find('care','h1');if(p.tasks.some(t=>t.id==='tc')||(p.logs||[]).some(l=>/시작/.test(l.text)))window.__b++},25);tDone(find('care','h1'),'ta')}");await A.wait_for_timeout(6500)
    ok('지운 처치·기록이 다시 나타나지 않음',await A.evaluate("()=>window.__b")==0);ok('서버에서도 지워져 있음',not w.T('tc') and len(w.T('ta').get('h') or [])==1);await fin(w)
async def 새카드(b):
    w=World(b);A,=await w.open(1);w.lag[0]=4;await before(w);await A.evaluate("()=>{S.p.care.unshift({id:'p-care-9',name:'구름',room:'3',chartNo:'33',species:'dog',category:'입원',tasks:[{id:'tz',name:'세파졸린 IV 1mL',every:12,due:Date.now()-60000}]});save('care');render()}");await A.wait_for_timeout(900)
    await A.evaluate("()=>{window.__g=0;setInterval(()=>{if(!find('care','p-care-9'))window.__g++},25)}");await A.wait_for_timeout(2500);await A.evaluate("()=>tDone(find('care','p-care-9'),'tz')");await A.wait_for_timeout(5500)
    t=((w.get(ROOM+'/care_patients/p-care-9') or {}).get('tasks') or [{}])[0];ok('새로 만든 카드가 목록에서 안 사라짐',await A.evaluate("()=>window.__g")==0);ok('새 카드에서 바로 누른 완료가 서버에 올라감',len(t.get('h') or [])==1,t);await fin(w)
async def 퇴원(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await before(w);await A.evaluate("()=>{const i=S.p.care.findIndex(p=>p.id==='h1');S.p.care.splice(i,1);save('care');render()}");await A.wait_for_timeout(700);await A.evaluate("()=>{window.__g=0;setInterval(()=>{if(find('care','h1'))window.__g++},25)}");await A.wait_for_timeout(5000)
    ok('뺀 카드가 다시 나타나지 않음',await A.evaluate("()=>window.__g")==0 and w.get(C1) is None);await fin(w)
async def 만들고지움(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await A.evaluate("()=>{S.p.care.unshift({id:'p-care-8',name:'까미',room:'4',chartNo:'44',species:'dog',category:'입원'});save('care');render()}");await A.wait_for_timeout(900)
    await A.evaluate("()=>{S.p.care=S.p.care.filter(p=>p.id!=='p-care-8');save('care');render()}");await A.wait_for_timeout(600);await A.evaluate("()=>{window.__g=0;setInterval(()=>{if(find('care','p-care-8'))window.__g++},25)}");await A.wait_for_timeout(5000)
    ok('카드를 만들자마자 지우면 다시 나타나지 않음',await A.evaluate("()=>window.__g")==0 and w.get(ROOM+'/care_patients/p-care-8') is None and await A.evaluate("()=>(MY.care_patients||[]).length")==0);await fin(w)
async def 취소(b):
    # 완료를 취소하는 순간 다른 기기가 같은 약의 용량을 고침 (예전엔 취소한 완료가 되살아났음)
    w=World(b);A,B=await w.open(2);await A.evaluate("()=>tDone(find('care','h1'),'ta')");await A.wait_for_timeout(2200);w.lag[0]=3
    await B.evaluate(ED,['ta',{"name":"세파졸린 IV 1.2mL (24mg/kg BID)","rx":{"n":"세파졸린","d":24,"f":"BID"}}]);await B.wait_for_timeout(900);n0=len(w.T('ta').get('h') or [])
    await A.evaluate("()=>{const p=find('care','h1'),t=p.tasks.find(t=>t.id==='ta');tUndo(p,t,t.h[0].due,null,true)}");await A.wait_for_timeout(5500);t=w.T('ta')
    ok('완료 취소와 용량 고침이 겹침: 취소도 용량도 남음',n0==1 and not t.get('h') and t['due']==w.due and '1.2mL' in t['name'],[n0,t]);v=[await x.evaluate("()=>{const t=find('care','h1').tasks.find(x=>x.id==='ta');return [(t.h||[]).length,/1\\.2mL/.test(t.name)]}") for x in (A,B)];ok('완료 취소와 용량 고침이 겹침: 두 기기 화면도 같음',v==[[0,True],[0,True]],v);await fin(w)
async def 다른기기(b):
    # 내가 계속 누르는 동안(3초 늦는 와이파이, 2.4초마다) 다른 기기가 바꾼 것이 제때 보이나 (예전엔 다 누를 때까지 멈춰 있었음)
    w=World(b);w.DB["rooms"]["songpa-baro-care"]["care_patients"]["h1"]["tasks"]+=[{"id":"x%d"%i,"name":"약%d IV 1mL"%i,"every":12,"due":w.due} for i in range(5)];A,=await w.open(1);w.lag[0]=3
    await A.evaluate("()=>{window.__see=null;const t0=performance.now();window.__iv2=setInterval(()=>{if(!window.__see&&find('care','h2').dx==='다른 기기')window.__see=(performance.now()-t0)/1000},25)}")
    async def tap():
        for i in range(5): await A.evaluate("(i)=>tDone(find('care','h1'),i)","x%d"%i);await A.wait_for_timeout(2400)
    async def oth(): await A.wait_for_timeout(1500);w.write(C2+'/dx','다른 기기')
    await asyncio.gather(tap(),oth());await A.wait_for_timeout(5500);s=await A.evaluate("()=>window.__see");ok('내가 계속 누르는 동안에도 다른 기기의 변경이 제때 보임(신호 3초 + 3.5초 안)',s is not None and s<1.5+3+3.5,s);await fin(w)
async def 답없음(b,lag):
    # 새 처치가 서버에는 저장됐는데 답이 안 옴(느리게 끊김, 다시 보낸 것까지 두 번) · 그 사이 그 처치를 체크하고 다른 처치도 완료함
    w=World(b);A,=await w.open(1);await A.evaluate("()=>tDone(find('care','h1'),'tb')");await A.wait_for_timeout(1800);w.lag[0]=lag;w.lose[0]=2;w.slow[0]=1;await A.evaluate("()=>{const p=find('care','h1');p.tasks.push({id:'tn',name:'메로페넴 IV 0.4mL',every:8,due:Date.now()-60000});save('care')}");await wait(lambda:asyncio.sleep(0,bool(w.T('tn'))),6);await A.wait_for_timeout(500)
    await A.evaluate("()=>{const t=find('care','h1').tasks.find(t=>t.id==='tn');t.pk={x:t.due,t:Date.now(),by:'박간호'};tDone(find('care','h1'),'ta')}");await wait(lambda:asyncio.sleep(0,not w.lose[0]),8);w.slow.clear();await A.wait_for_timeout(9000)
    ok(f'새 처치가 저장은 됐는데 답을 못 받은 때({lag}초 늦음): 그 사이 누른 ✓·완료가 서버에 남음',bool(w.T('tn').get('pk')) and len(w.T('ta').get('h') or [])==1 and len([t for t in w.get(C1+'/tasks') if t and t['id']=='tn'])==1,w.get(C1+'/tasks'));v=await A.evaluate("()=>{const T=find('care','h1').tasks;return [!!(T.find(t=>t.id==='tn')||{}).pk,(T.find(t=>t.id==='ta').h||[]).length]}");ok(f'새 처치가 저장은 됐는데 답을 못 받은 때({lag}초 늦음): 화면도 같음',v==[True,1],v);ok(f'답을 못 받은 적이 있어도 조건 없이 덮어쓰지 않음({lag}초 늦음)',not w.noif,w.noif);await fin(w)
async def 답없음뒤체크(b):
    # 새 처치가 저장은 됐는데 답을 못 받았고(방 사본에는 들어옴), 그 처치는 그대로 둔 채 다른 약을 체크함 → 예전엔 새 처치가 화면에서 몇 초 사라졌음
    w=World(b);A,=await w.open(1);await A.evaluate(OPEN);await A.evaluate("()=>tDone(find('care','h1'),'tb')");await A.wait_for_timeout(1800);w.lose[0]=2
    await A.evaluate("()=>{const p=find('care','h1');p.tasks.push({id:'tn',name:'메로페넴 IV 0.4mL',every:8,due:Date.now()-60000});save('care')}");await wait(lambda:asyncio.sleep(0,not w.lose[0]),8);await A.wait_for_timeout(700)
    raw=await A.evaluate("()=>!!Object.values(ST.care_patients.v.h1.tasks).find(t=>t&&t.id==='tn')&&!(SO.care.h1.tasks||[]).find(t=>t.id==='tn')");await A.evaluate(WATCH);w.lag[0]=3;await A.evaluate(TICK,'tc');await A.wait_for_timeout(8000);L=await A.evaluate(LOST)
    ok('새 처치의 답을 못 받은 뒤 다른 약을 체크해도 새 처치가 화면에서 안 사라짐',raw and not L,[raw,L]);ok('그때 서버에도 새 처치와 ✓가 다 있음',bool(w.T('tn')) and bool(w.T('tc').get('pk')),w.get(C1+'/tasks'));await fin(w)
async def 끊긴뒤(b,first):
    # 와이파이가 잠깐 끊겨 저장이 한 번 실패한 뒤에도, 다른 기기가 막 저장한 완료를 덮어쓰지 않음 (예전엔 한 번 끊기면 앱을 다시 열 때까지 목록 전체를 조건 없이 덮어썼음)
    w=World(b);A,=await w.open(1);await A.evaluate(OPEN);nm='저장한 적이 있는 기기' if first else '앱을 열고 첫 저장'
    if first: await A.evaluate(TICK,'ta');await A.wait_for_timeout(1800)
    w.down.add(0);await A.evaluate(TICK,'ta');await A.wait_for_timeout(1500);w.down.clear()
    r=await wait(lambda:asyncio.sleep(0,bool(w.T('ta').get('pk'))!=first),12);await A.wait_for_timeout(2500);ok(f'끊겼다 이어지면 못 보낸 것을 다시 보냄({nm})',r is not None,w.T('ta'));w.noif.clear()
    def other():
        t=json.loads(json.dumps(w.T('tb')));t.update(h=[{"due":t['due'],"t":int(time.time()*1000),"by":"김수의","lid":"lB"}],last={"t":int(time.time()*1000),"by":"김수의"},n=1,due=t['due']+12*3600000);w.write(C1+'/tasks/1',t)
    w.mid=other;await A.evaluate("()=>tDone(find('care','h1'),'tc')");await A.wait_for_timeout(4000)
    ok(f'끊긴 적이 있는 기기가 저장해도 다른 기기의 완료가 서버에 남음({nm})',w.mid is None and [len(w.T(i).get('h') or []) for i in ('tb','tc')]==[1,1],[w.T('tb'),w.T('tc')]);ok(f'끊긴 적이 있어도 조건부로 저장함({nm})',not w.noif,w.noif);v=await A.evaluate("()=>find('care','h1').tasks.map(t=>(t.h||[]).length)");ok(f'내 화면에도 다른 기기의 완료가 보임({nm})',v==[0,1,1],v);await fin(w)
async def 막힌망(b,how):
    # 조건부 저장을 정말로 막는 망에서도 저장은 됨 (예전 방식으로)
    w=World(b);w.block=how;A,=await w.open(1)
    for i in ('ta','tb'): await A.evaluate("(i)=>tDone(find('care','h1'),i)",i);await A.wait_for_timeout(1500)
    await A.wait_for_timeout(1500);ok(f'조건부 저장을 막는 망({how}): 완료가 저장되고 "전송 대기"가 안 남음',[len(w.T(i).get('h') or []) for i in ('ta','tb')]==[1,1] and len(w.get(C1+'/logs'))==3 and await A.evaluate("()=>DIRTY.size")==0,[w.T('ta'),w.T('tb'),w.get(C1+'/logs')]);await fin(w)
async def 기록고침(b):
    w=World(b);A,=await w.open(1);w.lag[0]=3;await A.evaluate("()=>{const p=find('care','h1');p.logs[0].text='메모 · 고친 글';save('care')}");await A.wait_for_timeout(1300)
    await A.evaluate("()=>{window.__g=0;setInterval(()=>{if(!(find('care','h1').logs||[]).some(l=>l.text==='메모 · 고친 글'))window.__g++},25);tDone(find('care','h1'),'ta')}");await A.wait_for_timeout(6000)
    ok('고친 기록 글이 옛 글로 안 돌아감',await A.evaluate("()=>window.__g")==0 and any(l and l['text']=='메모 · 고친 글' for l in w.get(C1+'/logs')) and len(w.get(C1+'/logs'))==2,w.get(C1+'/logs'));await fin(w)
async def 검진(b):
    w=World(b);A,=await w.open(1);await A.evaluate("()=>setRoom('checkup')");await A.wait_for_function("()=>S.live&&S.live.checkup&&find('checkup','k1')",timeout=20000);await A.wait_for_timeout(600);w.lag[0]=3
    w.write(ROOM+'/checkup_patients/k1/bw','5.1');await A.wait_for_timeout(350);await A.evaluate("()=>{const p=find('checkup','k1');p.soap.s='기침';save('checkup')}");await A.wait_for_timeout(1300);await A.evaluate("()=>{window.__g=0;setInterval(()=>{if(!/기침/.test(find('checkup','k1').soap.s))window.__g++},25);const p=find('checkup','k1');p.soap.p='재검';save('checkup')}")
    await A.wait_for_timeout(5500);ok('검진 S·O·A·P에 적은 글도 옛 값으로 안 돌아감',await A.evaluate("()=>window.__g")==0 and w.get(ROOM+'/checkup_patients/k1/soap')['s']=='기침',w.get(ROOM+'/checkup_patients/k1/soap'));await fin(w)
async def 포기(b):
    # 내 저장 직후 다른 기기가 같은 칸을 덮어써서 '내 모습'이 영영 안 보이는 경우: 신호가 살아 있으면 30초 뒤 서버 것으로, 연결이 죽어 있으면(신호 없음) 내 것을 지키고 있음
    w=World(b);A,=await w.open(1);w.slow[0]=1.2;f=asyncio.ensure_future(A.evaluate("()=>{const p=find('care','h1');p.dx='내 병명';save('care')}"))
    await wait(lambda:asyncio.sleep(0,(w.get(C1) or {}).get('dx')=='내 병명'),6);w.write(C1+'/dx','남이 고친 병명');await f;await A.wait_for_timeout(3500)
    n=await A.evaluate("()=>(MY.care_patients||[]).length");await A.evaluate("()=>{(MY.care_patients||[]).forEach(q=>q.t-=31000);RSLV=Date.now()-40000}");await A.evaluate("()=>flush('care_patients',SUB.care_patients)");a=await A.evaluate("()=>find('care','h1').dx")
    await A.evaluate("()=>window.__esPush('keep-alive',null)");await A.wait_for_timeout(300);z=await A.evaluate("()=>[find('care','h1').dx,(MY.care_patients||[]).length]");ok('신호가 끊긴 동안은 내 것을 지키고, 신호가 오면 서버 것으로 맞춤',(n==0 or a=='내 병명') and z==['남이 고친 병명',0],[n,a,z]);await fin(w)
async def 합치기(b):
    w=World(b);A,=await w.open(1);r=await A.evaluate("""()=>{const D=1000,b={id:'t',name:'약 1mL (BID)',every:12,due:D,rx:{d:20,f:'BID'}},M=(t,x,b0)=>tkMerge([t],b0===undefined?[b]:b0,[x])[0],pk={x:D,t:5,by:'박간호'},h1={due:D,t:5,by:'박간호',lid:'l1'},h2={due:D,t:7,by:'김수의',lid:'l2'};
     const a=M({...b,pk},{...b,name:'약 2mL (BID)',rx:{d:40,f:'BID'}}),c=M({...b,name:'약 2mL (BID)',rx:{d:40,f:'BID'}},{...b,name:'약 1mL (TID)',every:8,rx:{d:20,f:'TID'}}),d=M({...b,h:[h1],last:{t:5,by:'박간호'},n:1,due:D+12},{...b,h:[h2],last:{t:7,by:'김수의'},n:1,due:D+12}),
      e=M({...b,off:true},{...b,pk}),f=M({...b,name:'약 2mL (BID)'},{...b,pk:undefined},[{...b,pk}]),g=M({...b,h:[h1],due:D+12},{...b,pk},[]),i=M({...b,name:'약 2mL (BID)',rx:{d:40,f:'BID'}},{...b,h:[h2],n:1,last:{t:7,by:'김수의'},due:D+12});
     const c1={...b,h:[h1],last:{t:5,by:'박간호'},n:1,due:D+12},c0={...b,n:0,last:null,off:false},j=M({...c1,name:'약 2mL (BID)',rx:{d:40,f:'BID'}},c0,[c1]),k=M(c0,{...c1,name:'약 2mL (BID)',rx:{d:40,f:'BID'}},[c1]),l=M({...c1,off:true},c0,[c1]),
      q=M({...b,h:[{...h1,v:{t:39}}],due:D+12},{...b,h:[h1,h2],due:D+24},[{...b,h:[h1],due:D+12}]),L60=[...Array(60)].map((_,i)=>({due:i,t:i,by:'박간호',lid:'x'+i})),r=M({...b,h:L60,name:'약 2mL (BID)'},{...b,h:[...L60.slice(1),{...h2,t:99}]},[{...b,h:L60}]);
     const o={x:{a:[1,2,3]}};applyPath(o,'x/a/1',9);
     return {체크와용량:a.pk&&a.name==='약 2mL (BID)'&&a.rx.d===40,처방칸은한묶음:c.name==='약 1mL (TID)'&&c.every===8&&c.rx.f==='TID',완료둘다:d.h.length===2&&d.due===D+12&&d.last.by==='김수의',중단과체크:e.off===true&&!!e.pk,끔과용량:!f.pk&&f.name==='약 2mL (BID)',모르는처치:g.h.length===1&&g.due===D+12&&!!g.pk,모르는처치의용량:M({...b,name:'약 2mL (BID)',rx:{d:40,f:'BID'}},{...b,pk},[]).rx.d===40,완료와용량:i.h.length===1&&i.name==='약 2mL (BID)'&&i.due===D+12,내취소와용량:!j.h&&!j.last&&j.due===D&&j.rx.d===40,남의취소와용량:!k.h&&k.due===D&&k.rx.d===40,취소해도중단은그대로:l.off===true&&!l.h,기록값고침과완료:q.h.length===2&&(q.h[0].v||{}).t===39&&q.due===D+24,기록60개:(r.h||[]).length===60&&r.h[59].lid==='l2'&&r.name==='약 2mL (BID)',배열칸:JSON.stringify(o.x.a)==='{"0":1,"1":9,"2":3}'}}""")
    for k,v in r.items(): ok('합치기 규칙 · '+k,v is True or bool(v),r)
    await fin(w)
# 1/1 전체 점검에서 나온 것들
SLOW="()=>S.cached&&S.cached.care"
async def 켤때누름(b,끄고=False):
    """처음 받는 데 4초가 넘어 저장해 둔 옛 목록이 뜬 동안 누른 완료"""
    w=World(b);A,=await w.open(1);await A.wait_for_timeout(600);q=asyncio.Event();ini=w.esinit
    async def slow(src,u): await q.wait();return ini(src,u)
    nm='옛 목록'+('에서 누르고 앱을 껐다 켬' if 끄고 else '에서 누름')
    old=await A.context.storage_state();await A.context.close();ctx2=await b.new_context(viewport={"width":800,"height":1280},storage_state=old);await ctx2.add_init_script(INIT);await ctx2.expose_binding('__esInit',slow)
    async def op():
        pg=await ctx2.new_page();pg.on('pageerror',lambda e:w.errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await pg.route(re.compile(r'^https://'),lambda rt:w.handle(rt,0));await pg.goto(APP,wait_until='domcontentloaded');await pg.wait_for_function(SLOW,timeout=20000);return pg
    w.setp(C1+'/tasks/1/name','트라마돌 IV 0.3mL (3mg/kg BID)');w.setp(C1+'/dx','다른 기기가 고침')   # 그 사이 다른 기기가 고친 것
    P=await op();await P.evaluate("()=>{tDone(find('care','h1'),'ta')}");await P.wait_for_timeout(300);m=await P.evaluate("()=>[document.querySelector('#toast').textContent,document.querySelector('#syncTxt').textContent]")
    ok(nm+': 저장됐다고 하지 않고 적어 뒀다고 알려요','적어 뒀다가' in m[0] and '보기 전용' not in m[1],m)
    await P.evaluate("()=>discharge('h2',true)");await P.wait_for_timeout(400);m=await P.evaluate("()=>[document.querySelector('#toast').textContent,!!find('care','h2'),S.dis.length]");ok(nm+': 퇴원은 막고 카드가 그대로',m[1] and m[2]==0 and '퇴원' in m[0],m)
    if 끄고:
        await P.close();P=await op();ok(nm+': 옛 목록에도 완료가 보임',await P.evaluate("()=>find('care','h1').tasks[0].h.length")==1);await P.evaluate("()=>{tDone(find('care','h1'),'tc')}");await P.wait_for_timeout(300)
    q.set();await P.wait_for_timeout(4500);t=w.T('ta');ok(nm+': 연결되면 완료가 서버에 1건',len(t.get('h') or [])==1 and len([l for l in w.get(C1+'/logs') if l and '세파졸린' in l['text']])==1,t)
    if 끄고: ok(nm+': 앞뒤로 누른 것이 모두 감',len(w.T('tc').get('h') or [])==1)
    ok(nm+': 그사이 다른 기기가 고친 것도 남음','3mg/kg' in w.T('tb')['name'] and w.get(C1+'/dx')=='다른 기기가 고침' and not (w.T('tb').get('h')) and w.get(C2) is not None,w.get(C1))
    ok(nm+': 남겨 둔 것이 정리됨',await P.evaluate("()=>!localStorage.getItem('pend:songpa-baro-care:care')&&find('care','h1').tasks[0].h.length===1&&!S.cached.care"));await ctx2.close();w.pg=[];await fin(w)
ADD="([k,v])=>{const p=find('care','h1');p[k]=[...(Array.isArray(p[k])?p[k]:[]),v];save('care');render()}"
async def 함께적기(b,etag=True):
    w=World(b,etag);A,B=await w.open(2);w.lag={0:2,1:2};nm='' if etag else '(조건부 저장 없음)'
    for k,x,y in (('io',{'id':'io1','t':1,'k':'uo','ml':30},{'id':'io2','t':2,'k':'uo','ml':50}),('feed',{'id':'f1','t':1,'amt':'30g'},{'id':'f2','t':2,'amt':'1캔'}),('alerts','약 알레르기','NPO (금식)')):
        await A.evaluate(ADD,[k,x]);await A.wait_for_timeout(700 if not etag else 250);await B.evaluate(ADD,[k,y]);await A.wait_for_timeout(5500);v=w.get(C1+'/'+k);g=[await z.evaluate("(k)=>find('care','h1')[k]",k) for z in (A,B)]
        ok(f'두 기기가 함께 적음{nm} · {k}: 서버와 두 화면에 둘 다',v is not None and len(v)==2 and x in v and y in v and all(len(z)==2 for z in g),[v,g])
    # 지운 것은 지워지고, 다른 기기 것은 남고 · 끊긴 동안 적은 것도 합쳐짐
    await A.evaluate("()=>{const p=find('care','h1');p.feed=p.feed.filter(f=>f.id!=='f1');save('care')}");await A.wait_for_timeout(200);await B.evaluate(ADD,['feed',{'id':'f3','t':3,'amt':'10g'}]);await A.wait_for_timeout(5500);v=[f['id'] for f in w.get(C1+'/feed')];ok(f'한쪽이 지우고 한쪽이 더함{nm}',v==['f2','f3'],v)
    if etag:
        await A.evaluate(ADD,['anes',{'id':'a1','start':5,'bw':5,'rows':[],'drugs':[]}]);await A.wait_for_timeout(3500);w.down.add(0);await A.evaluate("()=>{const x=find('care','h1').anes[0];x.rows=[{t:10,hr:100}];save('care')}");await A.wait_for_timeout(500);await B.evaluate("()=>{const x=find('care','h1').anes[0];x.drugs=[{t:11,name:'가짜약'}];x.end=12;save('care')}");await B.wait_for_timeout(1200);w.down.discard(0)
        await A.wait_for_timeout(9500);v=w.get(C1+'/anes')[0];ok('끊겼던 기기의 모니터링과 다른 기기의 약·종료가 모두 남음',len(v.get('rows') or [])==1 and len(v.get('drugs') or [])==1 and v.get('end')==12,v)
    await fin(w)
async def 늦은완료(b):
    w=World(b);A,=await w.open(1)
    r=await A.evaluate("""async()=>{const H=36e5,out={};const run=async(ev,ago,mode,pick)=>{const p=find('care','h1'),t=p.tasks[0],now=Date.now();t.every=ev;t.h=[];t.due=now-ago*H;const d0=t.due;tDone(p,t.id,{quiet:true});await new Promise(r=>setTimeout(r,350));const a=(t.due-now)/H;if(mode)lateFix(mode,pick?hhmm(now-pick*H):'');await new Promise(r=>setTimeout(r,120));return [+a.toFixed(1),+((t.due-now)/H).toFixed(1),document.querySelector('#toast').textContent]};
      out.due=await run(8,9.5,'due');out.now=await run(8,9.5,'now');out.pick=await run(8,9.5,'pick',9);out.pick2=await run(8,9.5,'pick',.3);out.q24=await run(24,30,'due');return out}""")
    ok('늦게 누르고 "제시간에": 놓친 회차가 빨갛게 남고 알려 줌',r['due'][:2]==[6.5,-1.5] and '아직 남아' in r['due'][2],r);ok('"방금 했어요": 예전처럼 다음 회차로',r['now'][:2]==[6.5,6.5],r);ok('"이 시각": 그 시각부터 다시 셈',r['pick'][:2]==[6.5,-1.5] and r['pick2'][:2]==[6.5,6.5],r);ok('하루 한 번 약도',r['q24'][1]==-6,r)
    await A.evaluate("()=>{const p=find('care','h1'),t=p.tasks[0];t.every=12;t.h=[];const s=bidSlots(Date.now()).filter(x=>x<Date.now()-7e6);t.due=s[s.length-2];window.__d=s;tDone(p,t.id,{quiet:true})}");await A.wait_for_timeout(350);await A.evaluate("()=>lateFix('due')");ok('하루 두 번 약(09:30·20:30)도 바로 다음 회차가 남음',await A.evaluate("()=>find('care','h1').tasks[0].due===__d[__d.length-1]"));await fin(w)
async def fin(w):
    if w.errs: OUT.append('FAIL 화면 오류 '+str(w.errs[:2]))
    await w.close()
async def main():
    CASES=[('켤때누름',()),('켤때누름',(True,)),('함께적기',()),('함께적기',(False,)),('늦은완료',()),('연달아',(3,900)),('연달아',(8,2500)),('연달아',(0,700)),('연달아',(3,1300,False)),('완료',()),('끄기',(0,)),('끄기',(3,)),('끄기',(8,)),('다시연결',()),('용량',()),('되돌아감',()),('나눠서',()),('되돌린카드',()),('새것',()),('지움',()),('새카드',()),('퇴원',()),('만들고지움',()),('취소',()),('다른기기',()),('답없음',(0,)),('답없음',(6,)),('답없음뒤체크',()),('기록고침',()),('끊긴뒤',(True,)),('끊긴뒤',(False,)),('막힌망',('전부',)),('막힌망',('쓰기만',)),('검진',()),('포기',()),('합치기',())]
    pick=[a for a in sys.argv[1:]];CASES=[c for c in CASES if not pick or c[0] in pick];sem=asyncio.Semaphore(int(os.environ.get('N','7')))
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def run(n,a):
            async with sem:
                try: await globals()[n](b,*a)
                except Exception as e: OUT.append(f'FAIL {n}{a} 멈춤 · '+str(e).split(chr(10))[0][:200])
        await asyncio.gather(*[run(n,a) for n,a in CASES]);await b.close()
    bad=[x for x in OUT if x.startswith('FAIL')];print('\n'.join(OUT));print(f'{len(OUT)-len(bad)}/{len(OUT)} 통과');print('errors',bad)
    if bad: print('SOME FAILED');sys.exit(1)
asyncio.run(main())
