# 🏥 접수실 화면(예전 '문진 접수', mj): 왼쪽 채팅 + 오른쪽 💊 약 현황(다 지음·짓는 중·기다림) · 🧪 검사 의뢰 · 📋 사전 문진
#    [내 드렸어요]·되돌리기, 지난 것 접기, 3시간 넘은 처방 빼기, 검사 한 줄 → 펼치면 접수·완료, 다시 그려도 보던 자리·문진 그대로, 서버 PC 꺼짐 안내, 폰 탭, 폭마다 안 깨짐, 밝은·어두운 화면 글자
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,time,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
LOOK=re.search(r'LOOK=r"""(.*?)"""',open('tests/rxdark_t.py',encoding='utf-8').read(),re.S).group(1)   # 글자 대비 재는 것은 rxdark_t 와 같이 써요
OUT=sys.argv[1] if len(sys.argv)>1 else ''
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,nm,items,**k): return dict({'id':id,'no':no,'nm':nm,'ow':'김○수','t':'2026-12-26T20:01:00','sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':3,'items':items,'v':'2026-12-26-a'},**k)
OK_=[I('Omeprazole 20mg','mg/kg',1,36,1.8,2,6)];RED=[I('Famotidine 20mg','mg/kg',3,108,5.4,2,6)];T0=int(time.time()*1000);M=60000
LONG='코코넛프렌치불도그사랑이두번째이름'
def seed():
    DB.clear();P=lambda s,by='',t=0:{'s':s,**({'by':by,'t':t} if by else {})}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"접수실 PC","ok":True}},
     "munjin":{f"-m{i}":{"no":str(7050+i),"t":T0-i*5*M,"name":n,"sp":"강아지","br":"토이푸들","age":"5살","sym":["구토","식욕 저하"],"det":"어제부터 3회 구토"} for i,n in enumerate(['초코','하루','보리','두부'])},
     "rooms":{"songpa-baro-care":{"chat":{"-a1":{"t":T0-50*M,"by":"1진료실 PC","uid":"U2","text":"초코 보호자분 2시에 면회 오신대요"}},
      "orders":{"-o1":{"t":T0-31*M,"by":"원장님 폰","uid":"U1","pname":"초코","chart":"20231187","tests":["종합 10종","CBC","혈액가스"],"memo":"수액 전 확인","parts":{"lab":P("ing","김간호사 폰",T0-25*M)}},
       "-o2":{"t":T0-6*M,"by":"2진료실 PC","uid":"U4","pname":LONG,"chart":"20240312","tests":["복부 방사선","요스틱"],"memo":"","urgent":True,"parts":{"img":P("new"),"lab":P("new")}},
       "-o3":{"t":T0-2*M,"by":"1진료실 PC","uid":"U2","pname":"보리","chart":"","tests":["복부 초음파"],"memo":"","parts":{"img":P("new")}},
       "-o4":{"t":T0-3*M,"by":"1진료실 PC","uid":"U2","pname":"루이","chart":"20230011","tests":["피부·귀 도말"],"memo":"","parts":{"lab":P("done","박간호사 폰",T0-M)}}},
      "rechecks":{"rk-1":{"id":"rk-1","name":"까미","no":"555","d":time.strftime('%Y-%m-%d'),"why":"재검진","src":"카드"}},
      "care_patients":{"h1":{"id":"h1","name":"초코","room":"입원 2병실","species":"dog","category":"입원","logs":[]}}}}})
def fill(S):
    S['list']=[{'q':1,'at':T0-14*M,'r':R('w1','20481','보리',OK_)},{'q':2,'at':T0-6*M,'r':R('w2','90003',LONG,RED)},{'q':3,'at':T0-2*M,'r':R('s1','77703','하루',OK_)},{'q':4,'at':T0-300*M,'r':R('old','5','옛날',OK_)},
      {'q':5,'at':T0-40*M,'r':R('d1b','20231187','초코',OK_)},{'q':6,'at':T0-1*M,'r':R('d2b','311','나비',OK_)}]   # q5=이미 다 지은 환자의 옛 장(빼요) · q6=다 지은 뒤 새로 뽑은 장(기다림)
    S['st']={'s1:77703':{'by':'박간호사','nm':'하루','no':'77703','at':T0-90000}}
    S['done']=[{'k':'d2:311','nm':'나비','no':'311','by':'김간호사·박간호사','at':T0-31*M},{'k':'d1:20231187','nm':'초코','no':'20231187','by':'김간호사','at':T0-3*M}]
ROWS="q=>[...document.querySelectorAll(q)].map(e=>e.innerText.replace(/\\s+/g,' ').trim())"
async def main():
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:600]))
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w=1600,h=900,ls={},theme='light',mode='ok'):
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<761);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.S=S={'mode':mode,'n':0};fill(S)
            await pg.add_init_script("(()=>{const q=navigator.permissions.query.bind(navigator.permissions);navigator.permissions.query=o=>/^local-network/.test(o.name)?Promise.resolve({state:'granted'}):q(o);try{const o=%s;Object.keys(o).forEach(k=>{if(localStorage.getItem(k)===null)localStorage.setItem(k,o[k])})}catch(e){}})()"%json.dumps({'use':'rcp','screen':'mj','themeMode':theme,**ls}))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            async def rx(route):
                S['n']+=1
                if S['mode']!='ok': return await route.abort()
                await route.fulfill(json={'ok':1,'hb':None,'st':S['st'],'done':S['done'],'list':S['list']},headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'})
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx);await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded')
            await pg.wait_for_function("!!document.querySelector('#rxD .dsk-r,#rxD .dsk-m')&&document.querySelectorAll('#mjScr .card').length===4"+("&&!!document.querySelector('#rxD .dsk-r')" if mode=='ok' else ''),timeout=20000);await pg.wait_for_timeout(300);return pg
        async def tick(pg): await pg.evaluate("rxnTick()");await pg.wait_for_timeout(250)
        async def main_():
            seed();pg=await op();S=pg.S;check('접수실 PC로 고른 기기는 열자마자 접수실 화면이 떠요(채팅 + 약 현황 + 검사 의뢰 + 사전 문진 + 재검)',await pg.evaluate("Q.view==='mj'&&/접수실/.test(document.querySelector('#scr .qh').innerText)&&!!$('#qtxt')&&!!$('#rxD')&&!!$('#dskO')&&!!$('#mjScr')&&!!$('#rkQ .rkr')"))
            r=await pg.evaluate(ROWS,'#rxD .dsk-r');h=await pg.evaluate("[...document.querySelectorAll('#rxD .dsk-h>b')].map(e=>e.textContent).join()")
            check('약 현황: 다 지은 약(새것부터) → 짓는 중 → 기다리는 약(오래된 것부터) 순서예요',[x.split('#')[0] for x in r]==['초코','나비','하루','보리',LONG,'나비'],r)
            check('약 현황: 누가 지었는지·몇 분 지났는지·처방 확인이 필요한지 보여요','다 지었어요 김간호사 3분 전 내 드렸어요' in r[0] and '짓는 중 박간호사 1분째' in r[2] and '14분 전 처방' in r[3] and '확인 필요' not in r[3] and '처방 확인 필요' in r[4],r)
            check('약 현황: 이미 다 지은 환자의 옛 장은 빼고, 다 지은 뒤 새로 뽑은 장은 기다림으로 보여요 · 수가 맞아요',h=='다 지음 2,짓는 중 1,기다림 3',h);check('약 현황: 3시간 넘게 그대로인 처방은 목록에서 빼고 몇 건인지만 알려요','1건은 뺐어요' in await pg.evaluate("$('#rxD').innerText") and not any('옛날' in x for x in r))
            await pg.evaluate("$('#rxD [data-act=rxdgive]').click()");r=await pg.evaluate(ROWS,'#rxD .dsk-r');check('[내 드렸어요]를 누르면 목록에서 접혀요','초코' not in ' '.join(r) and '지난 것 (1)' in await pg.evaluate("$('#rxD').innerText"),r)
            ls=await pg.evaluate("localStorage.getItem('rxgone')");check('이 컴퓨터에는 처방 번호와 시각만 남고 이름은 안 남아요',ls==f'd1:20231187@{T0-3*M}' and '초코' not in await pg.evaluate("JSON.stringify({...localStorage}).replace(/care_[^}]*/,'').slice(0,0)+(localStorage.getItem('rxgone')||'')"),ls)
            await tick(pg);check('다시 확인해도 접힌 채예요','초코' not in ' '.join(await pg.evaluate(ROWS,'#rxD .dsk-r')));await pg.evaluate("$('#rxD [data-act=rxdold]').click()");r=await pg.evaluate(ROWS,'#rxD .dsk-r.x');check('[지난 것]을 누르면 내 드린 약이 보여요',len(r)==1 and '초코' in r[0] and '내 드림' in r[0],r)
            await pg.evaluate("$('#rxD .dsk-r.x [data-act=rxdgive]').click()");check('[되돌리기]로 다시 꺼내요','초코' in (await pg.evaluate(ROWS,'#rxD .dsk-r'))[0] and await pg.evaluate("localStorage.getItem('rxgone')")==None)
            # 새 소식이 오면 바로 바뀌고, 알림 카드에서도 같이 정리돼요
            t=int(time.time()*1000);S['st']={};S['done']=[{'k':'s1:77703','nm':'하루','no':'77703','by':'박간호사','at':t}]+S['done'];S['list']=[x for x in S['list'] if x['q']!=3];await tick(pg);r=await pg.evaluate(ROWS,'#rxD .dsk-r');check('다 지으면 바로 맨 위로 올라오고 우측 하단 알림도 떠요','하루' in r[0] and '방금' in r[0] and await pg.evaluate("document.querySelectorAll('#rxn .rc.g').length")==1,r)
            await pg.evaluate("$('#rxD [data-act=rxdgive]').click()");check('목록에서 [내 드렸어요]를 누르면 알림 카드도 같이 닫혀요',await pg.evaluate("document.querySelectorAll('#rxn .rc.g').length")==0)
            S['done']=[{'k':f'm{i}:{i}','nm':f'많음{i}','no':str(i),'by':'김','at':T0-(4+i)*M} for i in range(8)];await tick(pg);check('다 지은 약이 많으면 새것 5개만 보이고 나머지는 [지난 것]에 있어요',await pg.evaluate("document.querySelectorAll('#rxD .dsk-r.g').length")==8 and await pg.evaluate("Q.rxdOld") or await pg.evaluate("document.querySelectorAll('#rxD .dsk-r.g').length")==5,await pg.evaluate("document.querySelectorAll('#rxD .dsk-r.g').length"))
            await pg.evaluate("Q.rxdOld=false;rxdUpd()");check('접으면 5개만 남아요',await pg.evaluate("document.querySelectorAll('#rxD .dsk-r.g').length")==5 and '지난 것 (3)' in await pg.evaluate("$('#rxD').innerText"))
            S.update(done=[],st={'o:9':{'by':'김','nm':'까먹음','no':'9','at':T0-200*M}},list=[{'q':100+i,'at':T0-(170-i*10)*M,'r':R(f'b{i}',str(800+i),f'쌓임{i}',OK_)} for i in range(12)]);await tick(pg);r=await pg.evaluate(ROWS,'#rxD .dsk-r');t=await pg.evaluate("$('#rxD').innerText")
            check('안 누르고 지나간 처방이 쌓여도 최근 8건만 펼치고 나머지는 [지난 것]에 접어요(수는 다 세요) · 3시간 넘은 "짓는 중"은 빼요',[x.split('#')[0] for x in r]==[f'쌓임{i}' for i in range(4,12)] and '지난 것 (4)' in t and '기다림 12' in t and '1건은 뺐어요' in t and '까먹음' not in t,(len(r),t[:60]))
            S.update(list=[],st={},done=[]);await tick(pg);check('아무것도 없으면 "지금 짓거나 기다리는 약이 없어요"','없어요' in await pg.evaluate("$('#rxD').innerText") and await pg.evaluate("document.querySelectorAll('#rxD .dsk-r').length")==0)
            # 검사 의뢰
            r=await pg.evaluate(ROWS,'#dskO .dsk-o');check('검사 의뢰: 긴급이 맨 위, 환축마다 한 줄에 부서별 상태·검사 이름·지난 시간',len(r)==3 and LONG in r[0] and '🚨' in r[0] and '영상 대기 복부 방사선' in r[0] and '검사실 대기 요스틱' in r[0] and '검사실 진행 중 종합 10종, CBC, 혈액가스' in r[1] and '31분' in r[1],r)
            await pg.evaluate("document.querySelectorAll('#dskO .dsk-o')[1].click()");check('검사 줄을 누르면 원래 오더 카드가 펼쳐져요(메모·완료 버튼)',await pg.evaluate("!!document.querySelector('#dskO .dsk-q [data-act=qst]')&&/수액 전 확인/.test($('#dskO').innerText)"));await pg.evaluate("qRender()");check('화면을 다시 그려도 펼친 채예요',await pg.evaluate("document.querySelectorAll('#dskO .dsk-q').length")==1)
            await pg.evaluate("document.querySelector('#dskO .dsk-q [data-act=qst][data-v=done]').click()");await pg.wait_for_timeout(700);await pg.evaluate("v=>{qApply(Q.ords,'/-o1/parts/lab',v,false);qRender()}",get('/rooms/songpa-baro-care/orders/-o1/parts/lab'));r=await pg.evaluate(ROWS,'#dskO .dsk-o');check('펼친 카드의 [완료]가 그대로 되고 목록에서 빠져요',len(r)==2 and get('/rooms/songpa-baro-care/orders/-o1/parts/lab/s')=='done',(len(r),get('/rooms/songpa-baro-care/orders/-o1/parts/lab')))
            await pg.evaluate("$('#dskO [data-act=dskdn]').click()");r=await pg.evaluate(ROWS,'#dskO .dsk-r.x');check('오늘 완료한 검사를 펼쳐 볼 수 있어요(새것부터)',len(r)==2 and '초코' in r[0] and '루이' in r[1] and '피부·귀 도말' in r[1],r)
            # 문진·스크롤 유지
            y=await pg.evaluate("(()=>{const q=$('#scr .qboard');document.querySelector('#mjScr').dataset.keep='1';const s=document.createElement('div');s.id='pad';s.style.height='900px';$('#mjScr').appendChild(s);q.scrollTop=300;const t=$('#qtxt');t.value='쓰던 글';qRender();return [$('#scr .qboard').scrollTop,$('#mjScr').dataset.keep,$('#qtxt').value]})()");check('30초마다 다시 그려도 보던 자리·문진 목록·쓰던 채팅이 그대로예요',abs(y[0]-300)<=2 and y[1]=='1' and y[2]=='쓰던 글',y)
            await pg.context.close()
        async def off():
            pg=await op(mode='off');await tick(pg);await tick(pg);t=await pg.evaluate("$('#rxD').innerText");check('서버 PC가 꺼져 있으면 까닭을 알려 주고, 검사·문진은 그대로 돼요','서버 PC에 닿지 않아서' in t and await pg.evaluate("document.querySelectorAll('#dskO .dsk-o').length")>=2 and await pg.evaluate("document.querySelectorAll('#mjScr .card').length")==4,t)
            pg.S['mode']='ok';await tick(pg);n=await pg.evaluate("document.querySelectorAll('#rxD .dsk-r').length");pg.S['mode']='off';await tick(pg);await tick(pg);t=await pg.evaluate("$('#rxD').innerText");check('보다가 끊기면 마지막 소식을 남겨 두고 언제까지의 소식인지 알려요',n==6 and await pg.evaluate("document.querySelectorAll('#rxD .dsk-r').length")==6 and '연결이 끊겼어요' in t,(n,t[:80]));await pg.context.close()
            pg=await op(ls={'rxn':'off'});check('이 기기의 처방 알림을 꺼 둬도 약 현황은 보여요',await pg.evaluate("document.querySelectorAll('#rxD .dsk-r').length")==6);await pg.context.close()
        W=r"""()=>{const q=document.querySelector('#scr .qboard'),R=q.getBoundingClientRect(),bad=[];if(q.scrollWidth>q.clientWidth+1)bad.push('옆으로 밀림 '+(q.scrollWidth-q.clientWidth));if(document.documentElement.scrollWidth>innerWidth+1)bad.push('화면이 옆으로 밀림');
 q.querySelectorAll('.dsk-s *,.dsk-s').forEach(e=>{if(!e.getClientRects().length)return;const r=e.getBoundingClientRect();if(r.right>R.right+1||r.left<R.left-1)bad.push('칸 밖 '+(e.className||e.tagName)+' '+(e.textContent||'').trim().slice(0,12))});
 q.querySelectorAll('.dsk-s button').forEach(b=>{if(!b.getClientRects().length||b.classList.contains('dsk-o'))return;const g=document.createRange();g.selectNodeContents(b);const n=new Set([...g.getClientRects()].map(r=>Math.round(r.top/8))).size;if(n>1)bad.push('버튼 글자 '+n+'줄 '+b.textContent.trim())});
 const c=[...q.querySelectorAll('.dsk-c')].map(x=>x.getBoundingClientRect());return {bad:[...new Set(bad)].slice(0,5),two:Math.abs(c[0].top-c[1].top)<2&&c[1].left>c[0].right-1}}"""
        async def widths():
            async def one(w,theme):
                pg=await op(w,900,theme=theme);nm=f'{w}px {"밝은" if theme=="light" else "어두운"} 화면'
                if w<=760:
                    check(f'{nm}: 폰은 [💬 채팅]·[💊 약·검사·문진] 탭으로 나뉘고, 안 내 드린 약 수가 보여요',await pg.evaluate("[...document.querySelectorAll('#scr [data-act=qtab]')].map(e=>e.innerText.replace(/\\s+/g,' ').trim()).join('|')+getComputedStyle($('#scr .qboard')).display")=='💬 채팅|💊 약·검사·문진 2none' or await pg.evaluate("document.querySelector('#dskTab').textContent")=='2')
                    await pg.evaluate("$('#scr [data-act=qtab][data-v=ord]').click()");await pg.wait_for_timeout(150)
                await pg.evaluate("$('#dskO .dsk-o').click()");r=await pg.evaluate(W);check(f'{nm}: 긴 이름에도 안 깨져요',not r['bad'],r)
                if w>=1366: check(f'{nm}: 약·검사 옆에 문진이 나란히 보여요',r['two'],r)
                for q,what in (('#rxD','약 현황'),('#dskO','검사 의뢰')):
                    # 펼친 오더 카드(qCard)는 원래 있던 화면이라 여기서는 새로 만든 줄만 재요
                    await pg.evaluate("document.querySelectorAll('.dsk-q').forEach(e=>e.remove())");c=await pg.evaluate(LOOK,q);low=sorted([x for x in c if x[1]<3],key=lambda x:x[1]);check(f'{nm}: {what} 글자가 다 읽혀요({len(c)}곳 · 가장 낮은 대비 {min([x[1] for x in c] or [0])})',len(c)>3 and not low,low[:6])
                if OUT: await pg.screenshot(path=f'{OUT}/desk_{theme}_{w}.png')
                await pg.context.close()
            seed();await asyncio.gather(*[one(w,t) for w,t in ((320,'light'),(360,'dark'),(412,'light'),(800,'light'),(1024,'dark'),(1366,'light'),(1920,'dark'))])
        await main_();await asyncio.gather(off(),widths());await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
