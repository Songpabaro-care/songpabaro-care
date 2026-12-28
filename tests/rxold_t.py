# ⏪ 같은 환자의 처방이 여러 장일 때(12/28 코드맨 "한 번 뽑았는데 다른 게 나옴"): 먼저 뽑은 이전 처방이 지금 처방처럼 안 보이는지(크게 알림·흐리게·잠금), 달라진 약 안내, 지우기·이것도 짓기·되돌리기,
#    똑같은 장은 같이 지우기, 약이 다른 처방은 안 잠그기, 다른 기기에서 지은 것, 다시 뽑은 처방의 옛 경고 내리기
#    + 서버 PC가 다시 켜져 처방 번호가 1부터 시작해도 새 처방이 보이고 소리가 나는지(전에는 아까 끝낸 번호와 겹치면 안 보였어요)
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜)
import asyncio,re,sys,json,time
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,t,items,**k): return dict({'id':id,'no':no,'nm':'초코','ow':'김○수','t':'2026-12-28T'+t,'sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':4,'items':items,'v':'2026-12-26-a'},**k)
MET=I('Metronidazole 250mg','mg/kg',15,720,2.88,2,8);FAM=I('Famotidine 10mg','mg/kg',.5,24,2.4,2,8);DOX=I('Doxycycline 100mg','mg/kg',5,240,2.4,2,8);PWD=I('내복약-가루약','mg',0,0,0,1,1,'')
DIL=I('Diltiazem hydrochloride Inj.','mg/kg',.5,3,0,1,1,'IV');MAR=I('Maropitant Inj.','mg/kg',1,6,0,1,1,'SC')
OLD=R('a1','2002','15:10:20',[MET,FAM,DOX,PWD,DIL]);NEW=R('a2','2002','15:10:29',[MET,dict(FAM,q=1,qt=48,ea=4.8),DOX,PWD,MAR])
NOW=lambda:int(time.time()*1000)
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:600]),flush=True)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(lst,w=820,h=1100,done=[],st={}):
            """기기 하나 + 서버 PC 흉내(S). lst = [(번호, 몇 초 전에 왔는지, 처방)] · 되돌리기 7초는 fast(pg)를 부르기 전까지 멈춰 있어요(컴퓨터가 바빠도 안 흔들리게)"""
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<761);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));T=NOW()
            pg.S=S={'list':[],'done':list(done),'st':dict(st),'used':[],'del':[],'start':[],'code':200};pg.add=lambda *L:S['list'].extend({'q':q,'at':NOW()-int(a*1000),'r':r} for q,a,r in L);pg.add(*lst)
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
            async def rx(route):
                r=route.request;d=json.loads(r.post_data) if r.method=='POST' and r.post_data else {}
                if r.url.endswith('/rx/used'): S['used'].append(d);return await route.fulfill(status=S['code'],json={'ok':1,'dry':0,'n':1,'unk':0,'skip':0} if S['code']==200 else {'ok':0},headers=H)
                if r.url.endswith('/rx/del'): S['del'].append(d['q']);S['list']=[x for x in S['list'] if x['q'] not in d['q']];return await route.fulfill(json={'ok':1},headers=H)
                if r.url.endswith('/rx/done'): S['done'].append({'k':d['k'],'nm':d.get('nm',''),'no':d.get('no',''),'by':d.get('by',''),'at':NOW()});return await route.fulfill(json={'ok':1},headers=H)
                if r.url.endswith('/rx/start'): S['start'].append(d);S['st'].pop(d['k'],None) if d.get('cancel') else S['st'].__setitem__(d['k'],{'by':d.get('by',''),'nm':'초코','no':'2002','at':NOW()});return await route.fulfill(json={'ok':1},headers=H)
                await route.fulfill(json={'ok':1,'hb':{'age':5,'st':'ok'},'st':S['st'],'done':S['done'],'list':S['list']},headers=H)
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD",timeout=20000);await pg.wait_for_timeout(300)
            await pg.evaluate("(()=>{const o=setTimeout;window._t7=[];window.setTimeout=(f,ms,...a)=>{if(ms!==7000)return o(f,ms,...a);const id=o(()=>{},1e8);_t7.push([id,f]);return id};const c=clearTimeout;window.clearTimeout=i=>{_t7=_t7.filter(x=>x[0]!==i);c(i)};S.devShared=false;S.devName='간호폰';window._b=0;rxvBeep=()=>{_b++};rxvOpen()})()");await pg.evaluate("rxvPoll()");return pg
        tx=lambda pg:pg.evaluate("document.querySelector('#rxv').innerText")
        async def poll(pg,ms=250): await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(ms)
        async def cl(pg,a,ms=80):
            r=await pg.evaluate("a=>{const e=document.querySelector('#rxv [data-rv='+a+']');if(e)e.click();return !!e}",a);await pg.wait_for_timeout(ms);return r
        async def fast(pg,ms=120):
            """되돌리기 7초가 지난 것으로: 기다리던 일을 하고, 서버 PC로 보내기가 끝날 때까지"""
            await pg.evaluate("(async()=>{const L=_t7;_t7=[];for(const [,f] of L)await f()})()");await pg.wait_for_timeout(ms)
        BT="[...document.querySelectorAll('#rxv .rxv-act button')].map(e=>e.innerText.trim())"
        LOCK="!!document.querySelector('#rxv .rxv-paper.old')&&!document.querySelector('#rxv [data-rv=done]')&&!document.querySelector('#rxv [data-rv=pic]')&&!document.querySelector('#rxv [data-rv=mkstart]')"
        CHIP="[...document.querySelectorAll('#rxv .rxv-nl')].map(e=>{const c=e.querySelector('.rxv-chg');return c?e.querySelector('.rxv-nn').innerText.replace(/[^\\w .]/g,'').trim()+':'+c.innerText:''}).filter(Boolean).join()"
        # ① 사진 그대로: 옛 장 → 9초 뒤 고친 장
        async def main_flow():
            pg=await op([(1,60,OLD)]);t=await tx(pg);check('한 장만 있으면 예전과 똑같아요','이전 처방' not in t and '🔁' not in t and '대기 1장' in t and '이전 1장' not in t,t)
            pg.add((2,51,NEW));u=await pg.evaluate("(async()=>{await rxvPoll();document.querySelector('#rxv [data-rv=done]').click();return !RXV.undo&&rxvCur().g.id})()");t=await tx(pg);c=await pg.evaluate(CHIP)
            check('저절로 새 장으로 바뀐 직후에는 잠깐 안 눌려요(옛 장을 보고 누르던 손)',u=='a2',u)
            check('고친 장이 오면 새 장이 보이고, 앞 장에서 달라진 약을 알려요','처방일 : 2026-12-28 15:10:29' in t and '15:10:20 처방을 고쳐서 다시 뽑은 것 같아요' in t and '뺀 약 Diltiazem hydrochloride Inj.' in t and '새 약 Maropitant Inj.' in t and '고친 약 Famotidine 10mg (용량 0.5→1, EA 2.4→4.8)' in t,t)
            check('새 장의 약 줄에도 새로·고침 표시(그대로인 약은 없음)',c=='Famotidine 10mg:고침,Maropitant Inj.:새로',c);check('대기는 새 장만 세요','대기 1장 · 이전 1장' in t,t)
            await pg.evaluate("RXV.guard=0")
            await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[1].click()");t=await tx(pg);bt=await pg.evaluate(BT)
            check('옛 장 탭: 크게 "이전 처방이에요" + 새 처방을 보고 지으라고, 다 지었어요·사진·짓기 시작은 없어요','⏪ 이전 처방이에요 · 15:10:20' in t and '나중에 뽑은 15:10:29 처방이 따로 있어요. 보통은 그것만 지으면 돼요' in t and await pg.evaluate(LOCK) and bt==['새 처방 보기','🗑 이전 처방 지우기','이것도 지어야 해요'],(bt,t))
            await cl(pg,'tab');await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[1].click()");await pg.evaluate("document.querySelector('#rxv .rxv-act [data-rv=tab]').click()");check('[새 처방 보기]를 누르면 새 장으로','처방일 : 2026-12-28 15:10:29' in await tx(pg))
            await cl(pg,'done');t=await tx(pg);bt=await pg.evaluate(BT)
            check('새 장을 다 지으면: 남은 옛 장이 "이전 처방"으로 크게 떠요(전에는 지금 처방처럼 보였어요)','⏪ 이전 처방이에요 · 15:10:20' in t and '15:10:29 처방을 이미 지었어요' in t and '보통은 지우면 돼요' in t and '간호폰' in t and '대기 0장 · 이전 1장' in t and await pg.evaluate(LOCK) and bt==['🗑 이전 처방 지우기','이것도 지어야 해요'],(bt,t))
            check('종이가 흐려지고 "이전 처방"이 크게 찍혀요',await pg.evaluate("(()=>{const p=document.querySelector('#rxv .rxv-paper');return p.dataset.w==='이전 처방'&&getComputedStyle(p,'::after').content.includes('data-w')||getComputedStyle(p,'::after').content.includes('이전 처방')})()") and await pg.evaluate("+getComputedStyle(document.querySelector('#rxv .rxv-paper .tbl')).opacity<.6"))
            await pg.evaluate("(()=>{const p=rxvGroups()[0];rxvDone(p,p.list[0])})()");check('잠긴 장은 다 지었어요가 안 돼요',len(await pg.evaluate("RXV.undo.qs"))==1)
            await cl(pg,'olddel');t=await tx(pg);check('7초 안에 이전 처방을 지우면 되돌리기 하나로 묶여요','이전 처방 1장도 지워요' in t and '처방전이 오면 여기에 떠요' in t,t)
            await cl(pg,'undo');t=await tx(pg);check('되돌리면 두 장 다 돌아오고 새 장이 다시 지을 것이 돼요','대기 1장 · 이전 1장' in t and '다시 뽑은 것 같아요' in t and not await pg.evaluate("RXV.fin.size"),t)
            await cl(pg,'done');await cl(pg,'olddel');await fast(pg);S=pg.S;check('시간이 지나면 재고는 새 장만, 지우기는 두 장 다',[u['k'] for u in S['used']]==['a2:2002'] and sorted(sum(S['del'],[]))==[1,2],(S['used'],S['del']));await pg.context.close()
        # ② 이것도 지어야 해요 · 늦게 지우기 · 재고 실패
        async def keep():
            pg=await op([(1,60,OLD),(2,51,NEW)]);await cl(pg,'done');await fast(pg);await cl(pg,'noteok');await cl(pg,'oldkeep');t=await tx(pg)
            check('[이것도 지어야 해요]: 잠금이 풀리고 이전 처방이라는 안내는 작게 남아요','먼저 뽑은 이전 처방(15:10:20)이에요' in t and '✅ 다 지었어요' in t and '대기 1장' in t and not await pg.evaluate("document.querySelector('#rxv .rxv-paper.old')"),t)
            await cl(pg,'done');await pg.evaluate("(()=>{const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click()})()")
            await fast(pg);check('이전 처방도 지으면 재고로 보내요',[u['k'] for u in pg.S['used']]==['a2:2002','a1:2002'],pg.S['used']);await pg.context.close()
            pg=await op([(1,60,OLD),(2,51,NEW)]);await cl(pg,'done');await fast(pg);await cl(pg,'olddel');t=await tx(pg);await fast(pg);check('나중에 지워도 돼요(재고는 안 건드려요)','이전 처방 1장을 지웠어요' in t and pg.S['del'][-1]==[1] and len(pg.S['used'])==1,(t,pg.S['del']));await pg.context.close()
            pg=await op([(1,60,OLD),(2,51,NEW)]);pg.S['code']=502;await cl(pg,'done');await fast(pg);t=await tx(pg);check('재고 차감이 실패하면 새 장이 돌아오고 다시 지을 것이 돼요(옛 장이 지금 처방이 되지 않게)','재고 차감에 실패했어요' in t and '처방일 : 2026-12-28 15:10:29' in t and '대기 1장 · 이전 1장' in t and pg.S['del']==[] and not await pg.evaluate("RXV.fin.size"),t);await pg.context.close()
        # ③ 똑같은 장 · 약이 다른 처방 · 번호 없는 환자
        async def kinds():
            SAME=R('a3','2002','15:10:29',OLD['items']);OTH=R('a4','2002','15:40:00',[I('Tobramycin 점안액','EA',1,1,1,3,12,'OU'),PWD])
            pg=await op([(1,60,OLD),(2,51,SAME)]);t=await tx(pg);await cl(pg,'done');t2=await tx(pg);await fast(pg);check('똑같이 한 번 더 뽑은 장은 다 지었어요 한 번에 같이 지워요','같은 처방을 한 번 더 뽑았어요' in t and '똑같은 처방 1장도 같이 지워요' in t2 and sorted(sum(pg.S['del'],[]))==[1,2] and len(pg.S['used'])==1,(t,t2,pg.S['del']));await pg.context.close()
            pg=await op([(1,60,NEW),(2,10,OTH)]);t=await tx(pg);await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[1].click()");t1=await tx(pg);check('약이 다른 두 장은 둘 다 지을 처방이에요(가루약 줄만 같은 것은 같은 약으로 안 봐요)','대기 2장' in t and '이전 1장' not in t and '다른 처방' in t and '이전 처방이에요' not in t1 and '✅ 다 지었어요' in t1 and '달라짐' not in t1,(t,t1))
            await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[0].click()");await cl(pg,'done');t=await tx(pg);check('  하나를 지으면 남은 장은 다른 처방이라고만 알리고 안 잠가요','같은 환자의 다른 처방이에요(15:10:29)' in t and '✅ 다 지었어요' in t and '대기 1장' in t,t);await pg.context.close()
            pg=await op([(1,60,dict(OLD,no='')),(2,51,dict(NEW,no='')),(3,40,dict(SAME,no=''))]);t=await tx(pg);await cl(pg,'done');check('번호가 없는 환자는 같은 아이인지 몰라서 묶어 판단하지 않아요','대기 3장' in t and '🔁' not in t and len(await pg.evaluate("RXV.undo.qs"))==1,t);await pg.context.close()
        # ④ 다른 기기에서 지은 것 · 새로 켠 기기 · 지은 뒤 다시 뽑음
        async def others():
            pg=await op([(1,60,OLD),(2,51,NEW)]);pg.S['list']=pg.S['list'][:1];pg.S['done']=[{'k':'a2:2002','nm':'초코','no':'2002','by':'박간호','at':NOW()}];await poll(pg);t=await tx(pg);check('다른 기기에서 새 장을 지어도 이 기기의 옛 장이 이전 처방이 돼요','15:10:29 처방을 이미 지었어요' in t and '박간호' in t and await pg.evaluate(LOCK),t);await pg.context.close()
            pg=await op([(1,60,OLD)],done=[{'k':'a2:2002','nm':'초코','no':'2002','by':'박간호','at':NOW()-5000}]);t=await tx(pg);check('새로 켠 기기는 내용을 몰라도 확인하라고 알려요','이미 지은 처방인지 확인해 주세요' in t and '박간호' in t and '이 처방 지우기' in t and await pg.evaluate(LOCK),t);await pg.context.close()
            pg=await op([(1,60,OLD)],done=[{'k':'zz:2002','nm':'초코','no':'2002','by':'박간호','at':NOW()-9e5},{'k':'yy:7777','nm':'나비','no':'7777','by':'박간호','at':NOW()}]);check('이 처방보다 먼저 끝난 것·다른 환자 것은 상관없어요','확인해 주세요 ·' not in await tx(pg) and not await pg.evaluate("document.querySelector('#rxv .rxv-paper.old')"));await pg.context.close()
            pg=await op([(1,60,OLD)]);await cl(pg,'done');await fast(pg);await cl(pg,'noteok');pg.add((2,0,NEW));await poll(pg);t=await tx(pg);check('지은 뒤에 고친 장이 오면 무엇이 달라졌는지 알려요','이미 지은 15:10:20 처방' in t and '다시 뽑은 거예요' in t and '새 약 Maropitant Inj.' in t and '✅ 다 지었어요' in t,t)
            pg.S['list']=[];pg.add((3,0,R('a9','2002','18:00:00',OLD['items'])));await poll(pg);t=await tx(pg);check('  똑같은 것이 또 오면 두 번 짓지 않게 알려요','두 번 짓지 않게' in t and '약과 숫자는 모두 같아요' in t,t)
            await pg.evaluate("RXV.fin.forEach(f=>f.at-=4*36e5);rxvRender()");check('  다 지은 지 3시간이 넘으면 새 처방으로 봐요','두 번 짓지 않게' not in await tx(pg));await pg.context.close()
        # ⑤ 옛 장의 경고·짓는 중 · 이름은 글자로만
        async def warn():
            BAD=R('b1','3003','10:00:00',[MET,dict(FAM,q=5,qt=240,ea=24)]);FIX=R('b2','3003','10:03:00',[MET,FAM]);pg=await op([(1,60,BAD)],st={'b1:3003':{'by':'박간호','nm':'초코','no':'3003','at':NOW()}});t=await tx(pg);pg.add((2,1,FIX));await poll(pg);t2=await tx(pg)
            check('용량을 고쳐 다시 뽑으면 옛 장의 경고는 안 세요','경고' in t and '경고' not in t2 and '수의사' not in t2,(t,t2));check('옛 장을 짓던 사람이 있으면 새 장에서 알려요','박간호 님이 앞 장을 짓는 중이었어요' in t2,t2)
            await pg.evaluate("RXV.guard=0");await cl(pg,'done');await cl(pg,'olddel');n0=len(pg.S['start']);await fast(pg);check('이전 처방을 지우면 "짓는 중"도 꺼져요(7초 뒤)',n0==0 and pg.S['start']==[{'k':'b1:3003','cancel':1}],pg.S['start']);await pg.context.close()
            pg=await op([(1,60,BAD)]);await pg.evaluate("(()=>{rxvClose();document.querySelectorAll('#rxn .rc').forEach(e=>e.remove());RXN.cards.clear();RXN.kn.clear();RXN.seen=new Set();RXN.ok=Date.now();qls('rxn','all');qls('use','lab');qls('screen','lab')})()");J=lambda:{'list':pg.S['list'],'st':{},'done':[]};CD="[...document.querySelectorAll('#rxn .rc')].map(e=>e.innerText.replace(/\\s+/g,' ')).join(' / ')"
            a=await pg.evaluate("j=>{rxnTake(j,RXNW.clinic);return "+CD+"}",J());pg.add((2,0,FIX));c=await pg.evaluate("j=>{rxnTake(j,RXNW.clinic);return "+CD+"}",J());check('🔔 알림: 고친 처방이 오면 옛 처방의 "확인하세요" 카드는 내려가요','처방 확인하세요' in a and '확인하세요' not in c and '새 처방' in c,(a,c));await pg.context.close()
            X='<b>약</b> 5mg';pg=await op([(1,60,R('c1','4004','09:00:00',[MET,DOX])),(2,50,R('c2','4004','09:00:30',[MET,DOX,I(X,'mg/kg',1,1,1,1,4)]))]);t=await tx(pg);d=await pg.evaluate("document.querySelector('#rxv .rxv-od').innerText");check('약 이름은 글자 그대로 · 같은 분에 뽑은 장은 초까지 보여요',X in d and '09:00:30' in t.split('\n🔁')[0] and '09:00:00' in t,t);await pg.context.close()
        # ⑥ 서버 PC가 다시 켜져 번호가 1부터
        async def restart():
            N=R('n1','5001','11:00:00',[MET]);M=R('n2','5002','11:01:00',[MET]);pg=await op([(1,600,N),(2,590,M)])
            for _ in range(2): await cl(pg,'done');await fast(pg)
            check('두 장을 끝내면 비어요','처방전이 오면 여기에 떠요' in await tx(pg));b0=await pg.evaluate("_b");pg.S['list']=[];pg.S['done']=[];pg.add((1,2,OLD),(2,1,R('n3','5003','17:30:00',[DOX])));await poll(pg);t=await tx(pg)
            check('서버 PC가 다시 켜진 뒤 같은 번호로 온 새 처방도 보여요','대기 2장' in t and '2002' in t and '5003' in t,t);check('  새 처방 소리도 나요',await pg.evaluate("_b")>b0)
            # 지우는 7초 사이에 서버 PC가 다시 켜져 같은 번호의 다른 처방이 온 경우: 그 처방을 지우면 안 돼요
            pg.S['del'].clear();q=await pg.evaluate("(()=>{const p=rxvCur();rxvHide([...p.g.qs],'x');return p.g.qs[0]})()");n=int(q.split('@')[0]);pg.S['list']=[];pg.add((n,0,R('n9','5009','17:31:00',[FAM])));await poll(pg);await fast(pg);await poll(pg)
            check('  지우는 사이에 번호가 바뀌어도 다른 처방을 안 지워요',pg.S['del']==[] and '5009' in await tx(pg),(q,pg.S['del']));await pg.context.close()
        # 알약 사진 필수 약: 병원에서 놓은 주사(EA 0)는 찍을 알약이 없어요 · 가루약 줄은 약으로 안 봐요
        async def shot():
            pg=await op([]);r=await pg.evaluate("L=>L.map(it=>rxpNeed({items:[it]}).length)",[DIL,I('Diltiazem 30mg','mg/kg',1,12,.4,2,2),dict(DIL,ea=1),I('Insulin glargine','IU/kg',.5,3,1,2,8,'SC'),I('Diltiazem Inj.','','','','','','','',raw='mg/kg - - 1 1 IV'),FAM]);check('사진 필수: 나가는 약이 없는 주사 줄만 빼요(먹는 약·나가는 인슐린·못 읽은 줄은 그대로)',r==[0,1,1,1,1,0],r)
            r=await pg.evaluate("([a,b,c])=>[rxvLike(a,b),rxvLike(a,c)]",[{'items':[DOX,PWD]},{'items':[MET,PWD]},{'items':[dict(DOX,q=1),PWD,MET]}]);check('가루약 줄이 같다고 같은 처방으로 보지 않아요',r==[False,True],r)
            r=await pg.evaluate("n=>n.map(x=>rxvFee({n:x,rt:''}))",['내복약-가루약','내복약-알약','가루약 4일','내복약 Famotidine','물약병','추가조제']);check('내복약-가루약 줄은 조제료 줄로 봐요(약 이름이 있으면 아니에요)',r==[True,True,True,False,False,True],r);await pg.context.close()
        # ⑦ 모양: 옆으로 안 밀리고, 아래 버튼이 안 찌그러져요
        async def look(w,h):
            LONG=[MET,FAM,I('세프포독심프록세틸현탁용분말유한양행제네릭대용량100mg','mg/kg',5,1020,10.2,3,84)];pg=await op([(1,60,R('d1','6006','09:00:00',LONG+[DIL],nm='아주긴이름을가진초코')),(2,50,R('d2','6006','09:05:00',[MET,dict(FAM,q=1,qt=48,ea=4.8),dict(LONG[2],q=10,qt=2040,ea=20.4),MAR]))],w,h);bad=[]
            async def see(nm):
                r=await pg.evaluate("(()=>{const o=document.querySelector('#rxv'),B=[...document.querySelectorAll('#rxv .rxv-act button')].map(e=>e.getBoundingClientRect()),d=document.querySelector('#rxv .rxv-od').getBoundingClientRect();return {w:o.scrollWidth<=innerWidth,b:B.every(r=>r.height>=40&&r.height<=64&&r.left>=0&&r.right<=innerWidth),d:d.left>=0&&d.right<=innerWidth}})()")
                if not all(r.values()): bad.append((nm,r))
            await see('새 장');await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[1].click()");await see('옛 장');await pg.evaluate("document.querySelectorAll('#rxv .rxv-tl')[0].click()");await cl(pg,'done');await see('지은 뒤 옛 장');await cl(pg,'oldkeep');await see('이것도 짓기')
            check(f'{w}px: 안내와 버튼이 화면 안에 있고 안 찌그러져요',not bad,bad);await pg.context.close()
        async def guard(*fs):
            for f in fs:
                try: await f()
                except Exception as e: check('시험이 도중에 멈췄어요: '+getattr(f,'__name__','look'),False,repr(e))
        await asyncio.gather(guard(main_flow),guard(keep),guard(kinds),guard(others),guard(warn),guard(shot),guard(restart,*[(lambda w=w,h=h:look(w,h)) for w,h in ((360,740),(820,1100),(1280,800),(740,360))]))
        check('자바스크립트 오류 없음',not errs,errs);await b.close()
    print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
