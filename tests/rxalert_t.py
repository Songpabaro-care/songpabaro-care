# 🔔 처방 알림이 기기 자리에 맞게 뜨는지: 진료실=뽑힘·짓기 시작·다 지음·문제(보호자가 볼 수 있어 짧게·소리 없이 = '확인') / 접수실=짓기 시작·다 지음·문제 / 그 밖의 기기·폰=문제만
#    짓기 시작은 2초 · 가려진 창은 윈도우 알림으로도 · 소리 규칙 · ⚙ 설정(자동·전부·문제만·끔) · "로컬 네트워크" 묻기 전 안내 · 서버 PC가 꺼졌을 때 1분마다 · 밀린 소식은 조용히
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜)
import asyncio,re,sys,time,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,nm,items,**k): return dict({'id':id,'no':no,'nm':nm,'ow':'김○수','t':'2026-12-26T20:01:00','sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':3,'items':items,'v':'2026-12-26-a'},**k)
OK_=I('Omeprazole 20mg','mg/kg',1,36,1.8,2,6);RED=I('Famotidine 20mg','mg/kg',3,108,5.4,2,6);ORG=I('Famotidine 10mg','mg/kg',1.5,54,5.4,2,6);GABA=I('Gabapentin 100mg','mg/kg',10,360,3.6,2,6);JOIN=I('SID Prednisolone 5mg mg/kg sid     1     18    3.6   1   3 PO Camostat mesilate 200mg','mg/kg',3,108,.54,2,6)
NOW=lambda:int(time.time()*1000)
INIT=r"""(()=>{const q=navigator.permissions.query.bind(navigator.permissions);window.__lna='%s';navigator.permissions.query=o=>/^local-network/.test(o.name)?(__lna==='old'?Promise.reject(new TypeError('x')):Promise.resolve({state:__lna})):q(o);
 window._n=[];window._b=[];window.Notification=class{constructor(t,o){this.t=t;this.o=o;this.open=true;_n.push(this)}close(){this.open=false}static requestPermission(){return Promise.resolve('granted')}};Notification.permission='granted';
 try{const o=%s;Object.keys(o).forEach(k=>{if(localStorage.getItem(k)===null)localStorage.setItem(k,o[k])})}catch(e){}
 if(%s)window.Worker=function(){throw new Error('no worker')}})()"""
CARDS="[...document.querySelectorAll('#rxn .rc')].map(e=>e.classList.contains('o2')?'확인':({b:'시작',g:'끝',n:'새',o:'주황',r:'빨강'})[[...e.classList].find(c=>'bgor'.includes(c)&&c.length===1)||'n']).sort().join()"
HIDE="(h,f)=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>h});document.hasFocus=()=>f}"
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 PC","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:500]))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w=1366,h=800,ls={},lna='granted',noworker=False,url='index.html',name=None):
            """기기 하나: S=서버 PC 흉내(그 기기 것만), pg.k(…)=서버 PC에 새 소식을 넣고 바로 확인"""
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<761);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.S=S={'list':[],'st':{},'done':[],'n':0,'mode':'ok'};await pg.add_init_script(INIT%(lna,json.dumps(ls),'true' if noworker else 'false'))
            async def fb(route):
                if name and re.search(r'/devices/UIDtest99ZZ\.json',route.request.url) and route.request.method=='GET': return await route.fulfill(json={"name":name,"ok":True})
                return await handle2(route)
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),fb)
            async def rx(route):
                S['n']+=1
                if S['mode']!='ok': return await route.abort()
                await route.fulfill(json={'ok':1,'hb':{'age':5,'st':'ok'},'st':S['st'],'done':S['done'],'list':S['list']},headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
            await pg.goto('http://127.0.0.1:8123/'+url,wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD",timeout=20000);await pg.wait_for_timeout(300)
            await pg.evaluate("(()=>{const q=qBeep;qBeep=k=>{_b.push(k)};rxnStart()})()");await pg.wait_for_timeout(500);return pg
        async def tick(pg,ms=250): await pg.evaluate("rxnTick()");await pg.wait_for_timeout(ms)
        def news(S,i,t=None):   # 새 소식 네 가지를 한꺼번에
            t=t or NOW();S['list']=S['list']+[{'q':i*10+1,'at':t,'r':R(f'n{i}',f'{i}01','보리',[OK_,GABA])},{'q':i*10+2,'at':t,'r':R(f'r{i}',f'{i}02','코코',[RED])}];S['st']={**S['st'],f's{i}:{i}03':{'by':'박간호','nm':'하루','no':f'{i}03','at':t}};S['done']=S['done']+[{'k':f'd{i}:{i}04','nm':'초코','no':f'{i}04','by':'김간호','at':t}]
        ALL,RCP,ETC,ALLR='끝,새,시작,확인','끝,빨강,시작','빨강','끝,빨강,새,시작'   # ALL=진료실(문제 있는 처방은 조용한 '확인' 카드) · ALLR=그 밖의 기기에서 [전부]
        # ① 자리마다 뜨는 것 · 처음 확인할 땐 조용히 · 2초 · 8초
        async def place(nm,want,**k):
            pg=await op(**k);S=pg.S;news(S,1);await pg.evaluate("RXN.seen=null;RXN.stSeen=undefined");await tick(pg);c0=await pg.evaluate(CARDS)
            check(f'{nm}: 처음 확인할 때 이미 있던 소식은 조용해요',c0=='',c0)
            news(S,2);await tick(pg);t0=time.time();c1=await pg.evaluate(CARDS);check(f'{nm}: 새 소식 네 가지 중 {want.replace(",","·")}만 떠요',c1==want,c1)
            await tick(pg);check(f'{nm}: 같은 소식은 두 번 안 떠요',await pg.evaluate(CARDS)==want)
            if want!=ETC:
                await pg.wait_for_timeout(max(0,int((t0+1.4-time.time())*1000)));a=await pg.evaluate(CARDS);await pg.wait_for_timeout(max(0,int((t0+2.5-time.time())*1000)));c=await pg.evaluate(CARDS)
                check(f'{nm}: "짓기 시작"은 2초 뒤 저절로 사라져요','시작' in a and '시작' not in c,(a,c))
                await pg.wait_for_timeout(max(0,int((t0+8.7-time.time())*1000)));c=await pg.evaluate(CARDS);check(f'{nm}: "새 처방"은 8초 뒤 사라지고, "다 지었어요"와 문제 있는 처방은 남아요',c==('끝,확인' if want==ALL else '끝,빨강'),c)
            else: check(f'{nm}: 문제 있는 처방 카드는 10분 뒤 저절로 접혀요(벽 모니터·폰에 하루 종일 남지 않게)',await pg.evaluate("(()=>{let ms=0;const o=rxcSet;rxcSet=(f,m)=>{ms=m;return o(f,m)};rxnShow({id:'zz',no:'9',bw:6,items:%s},['z@1']);rxcSet=o;rxnDrop('zz|9');return ms})()"%json.dumps([RED]))==600000)
            S['list']=[x for x in S['list'] if x['r']['id']!='r2'];await tick(pg);c=await pg.evaluate(CARDS);check(f'{nm}: 문제 있는 처방이 처리되면(삭제·다 지었어요) 카드도 사라져요','빨강' not in c and '확인' not in c,c)
            await pg.context.close()
        # ② 가려진 창 → 윈도우 알림
        async def osn():
            pg=await op();S=pg.S;news(S,1);await tick(pg);check('창을 보고 있으면 윈도우 알림은 안 떠요(화면 카드만)',await pg.evaluate("_n.length")==0)
            await pg.evaluate("("+HIDE+")(true,false)");news(S,2);await tick(pg);r=await pg.evaluate("_n.map(x=>[x.t,x.o.requireInteraction,x.open])");T=' / '.join(x[0] for x in r)
            check('창이 가려져 있으면 네 가지 모두 윈도우 우측 하단 알림으로도 떠요',len(r)==4 and all(w in T for w in ('💊 새 처방 · 보리','💊 처방 확인 부탁해요 · 코코','🔵 하루 약 짓는 중','✅ 초코 약 다 지었어요')) and '🔴' not in T,r)
            check('진료실에서 화면에 붙어 있는 건 문제 있는 처방뿐이에요(다 지었어요는 윈도우가 몇 초 뒤 접어요)',len([x for x in r if x[1]])==1 and '처방 확인 부탁해요' in [x[0] for x in r if x[1]][0],r)
            await pg.wait_for_timeout(2300);check('짓기 시작 윈도우 알림도 2초 뒤 닫혀요',await pg.evaluate("_n.filter(x=>/^🔵/.test(x.t)).every(x=>!x.open)&&_n.filter(x=>/^✅/.test(x.t)).every(x=>x.open)"))
            await pg.evaluate("("+HIDE+")(false,false)");news(S,3);await tick(pg);check('창이 보여도 다른 프로그램을 쓰는 중이면 윈도우 알림이 떠요',await pg.evaluate("_n.length")==8)
            await pg.evaluate("[...document.querySelectorAll('#rxn .rc.g i')].forEach(e=>e.click())");check('카드를 닫으면 윈도우 알림도 같이 닫혀요',await pg.evaluate("_n.filter(x=>/^✅/.test(x.t)).every(x=>!x.open)"))
            p2=await pg.context.new_page();await p2.goto('http://127.0.0.1:8123/sw.js');await p2.evaluate("new BroadcastChannel('sb-q').postMessage('rx-see')");await pg.wait_for_timeout(150);news(S,4);await tick(pg);check('같은 컴퓨터에서 다른 케어 노트 창을 보고 있으면 윈도우 알림은 안 겹쳐 띄워요(화면 카드는 떠요)',await pg.evaluate("_n.length")==8 and '새' in await pg.evaluate(CARDS),await pg.evaluate("_n.length"));await pg.context.close()
            pg=await op(ls={'use':'rcp','screen':'mj'});await pg.evaluate("("+HIDE+")(true,false)");news(pg.S,1);await tick(pg);r=await pg.evaluate("_n.map(x=>[[...x.t][0],x.o.requireInteraction,x.o.body])");check('접수실에서는 "다 지었어요 · 내 드리세요"도 화면에 붙어 있어요',sorted(x[0] for x in r if x[1])==['✅','🔴'] and any(x[0]=='✅' and '내 드리세요' in x[2] for x in r),r);await pg.context.close()
        # ③ 소리
        async def snd():
            async def beeps(**k):
                pg=await op(**k);news(pg.S,1);await tick(pg);r=sorted(await pg.evaluate("_b"));return pg,r
            (a,ra),(c,rc),(d,rd),(e,re_),(f,rf),(g,rg)=await asyncio.gather(beeps(),beeps(ls={'use':'rcp','screen':'mj'}),beeps(ls={'use':'lab','screen':'lab'}),beeps(ls={'use':'lab','screen':'lab','snd_ord':'1'}),beeps(ls={'snd_ord':'1','snd_chat':'1'}),beeps(ls={'screen':'basic','snd_ord':'1'},w=900))
            check('소리: 진료실은 문제 있는 처방도 소리가 안 나요(보호자 앞이라 · 기기 소리를 켜 뒀어도)',ra==[] and rf==['res'],(ra,rf));   # 'res' = 다 지었어요 소리(기기 소리를 켠 진료실은 예전처럼 나요)check('소리: 접수실은 다 지었어요 + 문제 있는 처방',rc==['res','urg'],rc)
            check('소리: 그 밖의 기기는 소리를 꺼 뒀으면 조용히 카드만',rd==[],rd);check('소리: 그 밖의 기기도 소리를 켜 뒀으면 문제 있는 처방에 소리가 나요',re_==['urg'],re_)
            check('소리: 그 밖의 기기(케어 노트 화면)도 소리를 켜 뒀으면 문제 있는 처방에 소리가 나요',rg==['urg'],rg);await g.evaluate("_b.length=0;QPEER=Date.now()");news(g.S,2);await tick(g);check('소리: 같은 컴퓨터에 채팅 창이 따로 열려 있으면 이 창은 소리를 안 내요(두 번 울리지 않게)',await g.evaluate("_b")==[] and '빨강' in await g.evaluate(CARDS),(await g.evaluate("_b"),await g.evaluate(CARDS)))
            await asyncio.gather(*[x.context.close() for x in (a,c,d,e,f,g)])
        # ④ ⚙ 설정
        async def sets():
            pg=await op(ls={'use':'lab','screen':'lab','rxn':'1'});news(pg.S,1);await tick(pg);check('예전에 [처방 알림 켜기]를 눌러 둔 그 밖의 기기는 지금처럼 전부 받아요',await pg.evaluate(CARDS)==ALLR,await pg.evaluate(CARDS))
            await pg.evaluate("$('#qs').classList.add('open');qsRender()");on="[...document.querySelectorAll('#qsBody [data-act=rxnset].on')].map(e=>e.textContent).join()";check('⚙에 지금 고른 것이 보여요(전부)',await pg.evaluate(on)=='전부',await pg.evaluate(on))
            await pg.evaluate("$('#qsBody [data-act=rxnset][data-v=auto]').click()");check('⚙ 자동: 이 기기 자리를 같이 알려 줘요',await pg.evaluate(on)=='자동 · 그 밖의 기기' and '문제 있는 처방' in await pg.evaluate("document.querySelector('#qsBody').innerText"));news(pg.S,2);await tick(pg);check('⚙ 자동으로 바꾸면 문제 있는 처방만 떠요',await pg.evaluate(CARDS)==ETC,await pg.evaluate(CARDS))
            await pg.evaluate("$('#qsBody [data-act=rxnset][data-v=off]').click()");n0=pg.S['n'];news(pg.S,3);await tick(pg);check('⚙ 끔: 카드가 안 뜨고 서버 PC에 묻지도 않아요',await pg.evaluate(CARDS)=='' and pg.S['n']==n0,(await pg.evaluate(CARDS),pg.S['n'],n0))
            await pg.evaluate("$('#qsBody [data-act=rxnset][data-v=all]').click()");await pg.wait_for_timeout(300);news(pg.S,4);await tick(pg);check('⚙ 전부: 네 가지가 다 떠요',set((await pg.evaluate(CARDS)).split(','))>=set(ALLR.split(',')),await pg.evaluate(CARDS))
            await pg.evaluate("RXN.cards.forEach((c,k)=>rxnDrop(k));_n.length=0;$('#qsBody [data-act=rxntry]').click()");r=await pg.evaluate("[document.querySelectorAll('#rxn .rc').length,_n.length,[...document.querySelectorAll('#rxn .rc')].every(e=>/시험/.test(e.innerText))]");check('⚙ [한번 띄워 보기]: 이 기기에 뜰 네 가지를 화면 카드와 윈도우 알림으로 보여 줘요',r==[4,4,True],r)
            await pg.context.close()
            pg=await op(ls={'rxn':'0'});check('예전에 껐던 컴퓨터는 새 규칙(자동)으로 시작해요',await pg.evaluate("rxnSet()+rxnPlace()")=='autoclinic',await pg.evaluate("rxnSet()+rxnPlace()"));await pg.context.close()
        # ⑤ 자리 알아보기
        async def who():
            async def pl(**k):
                pg=await op(**k);r=await pg.evaluate("rxnPlace()");await pg.context.close();return r
            r=await asyncio.gather(pl(),pl(ls={'use':'rcp','screen':'mj'}),pl(ls={'screen':'mj'}),pl(url='index.html?w=mj'),pl(ls={'use':'clinic','screen':'clinic'},url='index.html?w=chat',w=900),pl(name='2진료실 태블릿',w=800,ls={'use':'tab','screen':'tab'}),pl(name='접수실 PC',ls={'use':'chat','screen':'chat'}),pl(ls={'use':'tx','screen':'tx'}),pl(w=390),pl(name='데스크 PC',ls={'use':'chat','screen':'chat'}),pl(name='원장실 데스크탑'))
            check('자리: 넓은 화면·자동=진료실, 접수실 용도/접수실 화면/접수실 창=접수실, 진료실 PC에서 따로 띄운 채팅 창=진료실, 이름에 진료·접수·데스크가 있으면 그 자리(데스크탑은 아님), 현황판·폰=그 밖',r==['clinic','rcp','rcp','rcp','clinic','clinic','rcp','etc','etc','rcp','clinic'],r)
        # ⑥ 크롬이 "로컬 네트워크"를 아직 안 물어본 컴퓨터
        async def lna():
            pg=await op(lna='prompt');S=pg.S;news(S,1);await tick(pg);check('아직 허용 전인 컴퓨터: 말없이 묻지 않고(요청 0번), 열자마자는 안내도 안 띄워요',S['n']==0 and await pg.evaluate("RXN.cards.size")==0,(S['n'],));check('⚙에 "아직 이 기기는 소식을 못 받아요 · [허용]"이 보여요','아직 이 기기는 서버 PC 소식을 못 받아요' in await pg.evaluate("rxnSetHtml()"))
            await pg.evaluate("RXN.t0-=61000");await tick(pg);t=await pg.evaluate("(document.querySelector('#rxn')||{}).innerText||''");check('1분 뒤 "처방 알림을 받을까요? · 허용을 눌러 주세요" 안내가 먼저 떠요',S['n']==0 and '허용' in t and '켜기' in t,t)
            await pg.evaluate("$('#rxn [data-rn=later]').click()");await tick(pg);check('[나중에]를 누르면 4시간 동안 다시 안 떠요',await pg.evaluate("RXN.cards.size")==0 and S['n']==0);await pg.evaluate("qls('rxnask',String(Date.now()-4.1*36e5))");await tick(pg);check('진료실·접수실은 4시간 뒤 다시 물어봐요',await pg.evaluate("RXN.cards.has('ask')"));await pg.evaluate("rxnDrop('ask');qls('use','lab');qls('screen','lab');qls('rxnask',String(Date.now()-4.1*36e5))");await tick(pg);check('그 밖의 기기는 2주에 한 번만 물어봐요',await pg.evaluate("rxnPlace()+RXN.cards.size")=='etc0');await pg.evaluate("qls('use',null);qls('screen',null)")
            await pg.evaluate("qls('rxnask','1')");await tick(pg);await pg.evaluate("$('#rxn [data-rn=go]').click()");await pg.wait_for_timeout(400);check('[켜기]를 누르면 그때 한 번 묻고, 허용되면 계속 받아요',S['n']==1 and await pg.evaluate("RXN.reach")==1,S['n']);news(S,2);await tick(pg);check('허용 뒤에는 알림이 떠요',await pg.evaluate(CARDS)==ALL,await pg.evaluate(CARDS));await pg.context.close()
            pg=await op(lna='prompt');S=pg.S;S['mode']='off';await pg.evaluate("rxnGo()");await pg.wait_for_timeout(300);n=S['n'];await tick(pg);await tick(pg);check('크롬이 물은 창을 그냥 닫으면 더 조르지 않아요(자꾸 물으면 크롬이 막아 버려요)',n==1 and S['n']==1,(n,S['n']));await pg.context.close()
            pg=await op(lna='denied');await tick(pg);await pg.evaluate("$('#qs').classList.add('open');qsRender()");check('막아 둔 컴퓨터는 조용하고, ⚙에 푸는 방법이 보여요',pg.S['n']==0 and "'로컬 네트워크'를 허용으로" in await pg.evaluate("$('#qsBody').innerText"));await pg.context.close()
            pg=await op(lna='old');check('묻지 않는 브라우저는 그냥 확인해요',pg.S['n']>=1);await pg.context.close()
        # ⑦ 끊김·밀린 소식·서버 PC 재시작·처방 화면
        async def gap():
            pg=await op();S=pg.S;await pg.evaluate("(()=>{window._ms=[];const o=rxcSet;rxcSet=(f,ms)=>{if(f===rxnTick)_ms.push(ms);return o(f,ms)}})()");await tick(pg);S['mode']='off'
            for _ in range(3): await tick(pg,120)
            m=await pg.evaluate("_ms");check('평소엔 6초마다, 서버 PC에 세 번 안 닿으면 1분마다 확인해요',m[0]==6000 and m[-1]==60000,m);S['mode']='ok'
            news(S,1);await pg.evaluate("RXN.ok-=200000");await tick(pg);c=await pg.evaluate(CARDS);check('한참 끊겼다 이어지면 밀린 소식은 조용히, 아직 남아 있는 문제 처방만 떠요',c=='확인' and await pg.evaluate("_ms[_ms.length-1]")==6000,c)
            S.update(list=[],st={},done=[]);await tick(pg);check('서버 PC를 껐다 켜서 비면 카드도 사라져요',await pg.evaluate(CARDS)=='');news(S,1,NOW()+5);await tick(pg);check('서버 PC를 껐다 켜서 번호가 1부터 다시 시작해도 새 소식으로 알려요',await pg.evaluate(CARDS)==ALL,await pg.evaluate(CARDS))
            await pg.evaluate("RXN.cards.forEach((c,k)=>rxnDrop(k));rxvOpen()");await pg.wait_for_timeout(300);news(S,2);await tick(pg);check('💊 처방 화면을 열어 둔 기기에는 안 떠요',await pg.evaluate(CARDS)=='')
            await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(300)   # 처방 화면은 3초마다 스스로 확인해요 → 그 화면에 보인 소식은 알린 것
            await pg.evaluate("rxvClose()");await tick(pg);check('처방 화면을 닫아도 그동안(그 화면에 보였던) 소식이 한꺼번에 쏟아지지 않아요',await pg.evaluate(CARDS)=='',await pg.evaluate(CARDS));news(S,3);await tick(pg);check('닫은 뒤 새 소식부터는 다시 떠요',await pg.evaluate(CARDS)==ALL,await pg.evaluate(CARDS))
            S['list']=S['list']+[{'q':91,'at':NOW(),'r':R('r3','302','코코',[RED])}];await tick(pg);S['list']=[x for x in S['list'] if x['q']!=32];await tick(pg);J="[...document.querySelectorAll('#rxn .rc.o2')].map(e=>e.dataset.no).join()";check('같은 처방을 또 뽑고 첫 장을 지워도, 남은 장이 있으면 카드가 남아요',await pg.evaluate(J)=='302',await pg.evaluate(J))
            await pg.evaluate("RXN.cards.forEach((c,k)=>rxnDrop(k));rxvOpen()");await pg.wait_for_timeout(300);await pg.evaluate("rxvClose()");news(S,5);await tick(pg);check('처방 화면을 닫은 바로 뒤에 온 소식은 놓치지 않고 떠요',await pg.evaluate(CARDS)==ALL,await pg.evaluate(CARDS));await pg.context.close()
        # ⑧ 내용 · 누르기 · 워커 없는 브라우저
        async def body():
            pg=await op(noworker=True,ls={'use':'lab','screen':'lab','rxn':'all'});S=pg.S;t=NOW();S['list']=[{'q':1,'at':t,'r':R('g1','11','가바',[OK_,GABA])},{'q':2,'at':t,'r':R('o1','12','주황',[ORG])},{'q':3,'at':t,'r':R('j1','13','<b>붙음</b>',[JOIN])}];S['st']={'q:14':{'by':'박간호','nm':'하루','no':'14','at':t}};await tick(pg)
            x=await pg.evaluate("[...document.querySelectorAll('#rxn .rc')].map(e=>[e.className,e.innerText.replace(/\\s+/g,' ')])");T={y[1][:14]:y for y in x}
            check('새 처방 카드에 약이 몇 종인지와 함량 확인할 약이 보여요(함량 두 가지는 "문제"가 아니에요)',any('rc n' in y[0] and '약 2종' in y[1] and 'Gabapentin' in y[1] for y in x),x);check('기준 넘는 용량·읽기 의심은 주황 카드예요',sum('rc o' in y[0] for y in x)==2 and any('종이 확인' in y[1] for y in x),x);check('이름 글자는 그대로 글자로만 보여요(코드로 안 읽어요)',any('<b>붙음</b>' in y[1] for y in x))
            await pg.wait_for_timeout(2100);check('워커가 안 되는 브라우저도 2초 뒤 닫혀요','시작' not in await pg.evaluate(CARDS));S['done']=[{'k':'z:1','nm':'끝','no':'1','by':'김','at':NOW()}];await tick(pg);await pg.evaluate("document.querySelector('#rxn .rc.g').click()");check('"다 지었어요" 카드는 누르면 닫히기만 해요',await pg.evaluate("!RXV.on&&!document.querySelector('#rxn .rc.g')"))
            await pg.evaluate("document.querySelector('#rxn .rc.o').click()");await pg.wait_for_timeout(200);check('문제 있는 처방 카드를 누르면 처방 화면에 그 환자가 열려요',await pg.evaluate("RXV.on&&RXV.sel")=='12',await pg.evaluate("[RXV.on,RXV.sel]"));await pg.context.close()
        for grp in ([place('진료실',ALL),place('접수실',RCP,ls={'use':'rcp','screen':'mj'}),place('검사실',ETC,ls={'use':'lab','screen':'lab'}),place('폰',ETC,w=360,h=780),osn()],[snd(),sets(),body()],[who(),lna(),gap()]): await asyncio.gather(*grp)
        bad=[x for x in LOG if '/rx' in x or 'rxn' in x];check('처방 소식은 Firebase로 안 나가요',not bad,bad[:3]);await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
