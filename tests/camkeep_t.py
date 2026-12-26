# 🕘 안 보낸 사진 보관(케어 사진 cam.html): 환축을 안 고르고 닫아도 이 폰에 남음 · 묶음 고르기 · 보관 시간 설정·만료 · 보내다 닫히면 이어서(두 장 안 됨) · 카드가 바뀌면 멈춤 · 저장소가 막힌 폰 · 승인이 풀리면 비움
# `python3 -m http.server 8123` 후 실행 · 가짜 폰(lens_t.py)
import asyncio,re,sys,json
src=open('tests/lens_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
MAIN=[cam('main',0,AF)];R='songpa-baro-care';NET={'n':0,'dev':'ok','puts':[]}
async def h3(route):
    r=route.request
    if 'photo.baroah' in r.url: return await route.abort()
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',r.url)
    if m and r.method=='GET': NET['n']+=1
    if m and m.group(1).startswith('/devices/') and r.method=='GET' and NET['dev']!='ok':
        return await (route.abort() if NET['dev']=='cut' else route.fulfill(status=401,json={'error':'Permission denied'}))
    q=m and re.match(rf'/labx/{R}/dpu/(\w+)$',m.group(1))
    if q and r.method=='PUT':
        NET['puts'].append(q.group(1))
        if SRV['on']: DB.get('labx',{}).get(R,{}).get('dpu',{}).pop(q.group(1),None)   # 켜진 서버 PC는 전에 올려 둔 것도 가져가고 지워요
    return await handle2(route)
def card(i,n,no): return {"id":i,"name":n,"chartNo":no,"species":"dog","category":"입원"}
async def main():
    P={"h1":card("h1","보리","0012345"),"h2":card("h2","콩이","0088"),"h3":card("h3","초코","0777")}
    DB.update({"admins":{"UIDx":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{R:{"checkup_patients":{},"care_patients":P}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    F=lambda no:SRV['files'].get(no,{})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        async def ctx(ini=''):
            c=await b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);c.set_default_timeout(9000)
            await c.add_init_script(LOGIN+phone(MAIN)+";addEventListener('DOMContentLoaded',()=>{if(window.CFG0)CFG0()});"+ini);await c.route(re.compile(r'https://.*(googleapis|firebasedatabase|photo\.baroah)'),h3)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.dlg=[]
            async def dl(d): g.dlg.append((d.type,d.message));await (d.dismiss() if g.no else d.accept())
            g.no=False;g.on('dialog',lambda d:asyncio.ensure_future(dl(d)));return c,g
        U='http://127.0.0.1:8123/cam.html'
        async def ready(g): await g.wait_for_function("!!CAM.st&&$('#v').videoWidth>0");await g.evaluate("CFG.gap=60;CFG.tries=8");await g.wait_for_timeout(250)
        async def open_(g): await g.goto(U);await ready(g)
        async def again(g): g.dlg.clear();await g.reload();await ready(g)
        async def shot(g,k=1):
            for _ in range(k): n=await g.evaluate("Q.length");await g.click('#shot');await g.wait_for_function(f"Q.length==={n+1}&&!CAM.busy")
        store=lambda g:g.evaluate("kdo('readonly',o=>o.getAll()).then(a=>a.sort((x,y)=>x.t-y.t).map(r=>({id:r.id,to:r.to&&r.to.n,room:r.room,n:r.j.byteLength,h:Math.round((Date.now()-r.t)/36e5)})))")
        # 저장된 사진 중 앞에서부터 k장의 찍은 시각을 h시간 전으로
        age=lambda g,h,k=99:g.evaluate("async([h,k])=>{const a=(await kdo('readonly',o=>o.getAll())).sort((x,y)=>x.t-y.t).slice(0,k);for(const r of a){r.t-=h*36e5;await kdo('readwrite',o=>o.put(r))}}",[h,k])
        old="(e=>e.style.display==='block'?e.textContent:'')($('#old'))"
        toast=lambda g:g.evaluate("$('#toast').textContent")
        async def pick(g,k): await g.wait_for_function("Date.now()>LOCK");await g.click(f'[data-to][data-k^="{k}"]')   # 화면이 막 바뀐 0.7초 동안은 환축 버튼을 안 받아요(두 번 눌림 막기)
        c,g=await ctx();await g.evaluate("0");await open_(g);await g.evaluate("CAM.sharp=false")
        check('남은 사진이 없으면 알림도 없음',await g.evaluate(old)=='')
        # ---- 바쁠 때: 찍기만 하고 닫음
        await shot(g,2);a=await store(g);check('찍는 즉시 이 폰에 보관(사진 내용까지)',len(a)==2 and all(x['n']>5000 and x['to'] is None and x['room']==R for x in a))
        await age(g,.1);await shot(g,3);NET['n']=0;n0=await g.evaluate("JSON.stringify(Q.map(x=>x.id))")
        await again(g);check('닫아도 붙잡지 않음(보관했으니까)',g.dlg==[])
        check('다시 열면 5장이 그대로 · 화면에 알림',await g.evaluate("JSON.stringify(Q.map(x=>x.id))")==n0 and '환축 안 고른 사진 5장' in await g.evaluate(old))
        check('카메라가 먼저 · 그때까지 방은 안 읽음',NET['n']==0 and await g.evaluate("SCR==='cam'&&!!CAM.st"))
        await g.screenshot(path='/tmp/camkeep1.png');await g.click('#old');await g.wait_for_function("PT.st==='ok'")
        t=await g.evaluate("[...document.querySelectorAll('.gh span')].map(e=>e.textContent.replace(/\\s+/g,' '))")
        check('찍은 시각이 벌어진 사진은 묶음 두 개 · 시각·장수·남은 시간',len(t)==2 and '2장' in t[0] and '3장' in t[1] and '24시간 뒤 지워짐' in t[1] and bool(re.search(r'\d\d:\d\d',t[0])))
        check('전에 찍어 둔 사진은 처음에 아무것도 안 골라져 있음(누구 사진인지 보고 고르게)',await g.evaluate("Q.every(x=>!x.use)&&[...document.querySelectorAll('[data-to]')].every(b=>b.disabled)"))
        await g.click('[data-grp="0,2"]');check('묶음 고르기 한 번에 그 묶음만',await g.evaluate("Q.map(x=>+x.use).join('')")=='11000');await g.screenshot(path='/tmp/camkeep2.png',full_page=True)
        await g.click('[data-grp="0,2"]');check('다시 누르면 묶음 해제',await g.evaluate("Q.every(x=>!x.use)"));await g.click('[data-grp="0,2"]')
        await g.click('[data-big="3"]');check('🔍 크게 보기 · 누르면 닫힘',await g.evaluate("$('#big').style.display==='grid'&&$('#big img').naturalWidth>900"));await g.click('#big');check('크게 보기가 닫힘',await g.evaluate("$('#big').style.display==='none'"))
        await pick(g,'보리');await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");await g.wait_for_timeout(150)
        check('고른 묶음만 그 환축으로',len(F('12345'))==2 and set(F('12345'))=={x['id'] for x in a});check('보낸 사진은 이 폰에서 지움',len(await store(g))==3)
        await g.click('[data-del="0"]');await g.wait_for_timeout(100);check('🗑도 이 폰에서 지움',len(await store(g))==2)
        await again(g);check('보낸 것·지운 것은 다시 안 나옴','안 고른 사진 2장' in await g.evaluate(old) and await g.evaluate("SENT.length")==0)
        # ---- 보관 시간
        await g.click('#done');check('처음 보관 시간은 24시간',await g.evaluate("$('#kp').value")=='24')
        await age(g,7,1);await again(g);await g.click('#done');g.no=True;g.dlg.clear();await g.select_option('#kp','6');await g.wait_for_timeout(150)
        check('줄이면 지워질 장수를 먼저 물어봄 · 아니요면 그대로',len(g.dlg)==1 and '1장이 바로 지워져요' in g.dlg[0][1] and await g.evaluate("$('#kp').value==='24'&&Q.length===2&&localStorage.camKeep===undefined"))
        g.no=False;await g.select_option('#kp','6');await g.wait_for_timeout(200);check('예면 6시간 지난 것만 지움',await g.evaluate("Q.length")==1 and len(await store(g))==1 and '지웠어요' in await toast(g))
        g.dlg.clear();await g.select_option('#kp','72');await g.wait_for_timeout(100);check('늘리면 안 물어보고 바꿈 · 기억',g.dlg==[] and await g.evaluate("localStorage.camKeep")=='72')
        await age(g,50);await again(g);await g.click('#done');t=await g.evaluate("$('.gh').textContent");check('3일로 두면 50시간 전 사진도 남음 · 날짜와 남은 시간',await g.evaluate("Q.length")==1 and '22시간 뒤' in t and bool(re.search(r'\d+/\d+ \d\d:\d\d|어제',t)))
        await age(g,23);await again(g);check('시간이 지난 사진은 열 때 지우고 알림',await g.evaluate("Q.length")==0 and await store(g)==[] and '1장을 지웠어요' in await toast(g) and await g.evaluate(old)=='')
        await g.evaluate("localStorage.removeItem('camKeep');CAM.sharp=false")
        # 열어 둔 채로 시간이 지나도(돌아올 때) 지움
        await shot(g,1);await g.evaluate("Q[0].t-=25*36e5;Object.defineProperty(document,'hidden',{value:false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))");await g.wait_for_timeout(200);check('열어 둔 화면도 돌아올 때 확인해서 지움',await g.evaluate("Q.length")==0 and await store(g)==[]);await ready(g)
        # ---- 보내는 중에 닫힘
        SRV['on']=False;NET['puts'].clear();await shot(g,2);await g.click('#done');await g.evaluate("CFG.tries=400");await pick(g,'콩이');await g.wait_for_function("SENT[0]&&SENT[0].st==='up'");await g.wait_for_timeout(300)
        a=await store(g);check('고른 환축도 같이 보관',[x['to'] for x in a]==['콩이','콩이']);g.dlg.clear();await g.reload();check('보내는 중에 닫으려 하면 한 번 붙잡음',[x[0] for x in g.dlg]==['beforeunload'])
        SRV['on']=True;await ready(g);await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");await g.wait_for_timeout(200)
        check('다시 열면 저절로 이어서 보냄 · 알림','이어서 보냈어요' in await toast(g) and await store(g)==[] and await g.evaluate(old)=='')
        check('서버 PC에는 사진마다 한 장씩만(같은 번호)',set(F('88'))=={x['id'] for x in a} and len(NET['puts'])==4 and len(set(NET['puts']))==2)
        # 못 보낸 채(서버 PC 꺼짐) 닫음 → 그사이 카드 번호가 바뀜 → 안 보내고 고르기 전으로
        SRV['on']=False;await g.evaluate("CAM.sharp=false");await shot(g,1);await g.click('#done');await g.evaluate("CFG.tries=3");await pick(g,'초코');await g.wait_for_function("SENT[0]&&SENT[0].st==='bad'")
        await g.click('[data-a=cam]');check('못 보낸 사진도 카메라 화면에 알림','못 보낸 사진 1장' in await g.evaluate(old));P['h3']['chartNo']='0999';SRV['on']=True
        await again(g);check('못 보낸 사진은 보관돼 있어 닫을 때 안 붙잡음',g.dlg==[]);await g.wait_for_function("Q.length===1");await g.wait_for_timeout(150)
        check('카드 번호가 바뀌었으면 안 보내고 돌려놓음 · 알림',F('777')=={} and F('999')=={} and '돌려놨어요' in await toast(g) and [x['to'] for x in await store(g)]==[None])
        await g.click('#done');await g.wait_for_function("PT.st==='ok'");check('돌려놓은 사진은 저절로 고르지 않음',await g.evaluate("!Q[0].use"));await g.click('[data-use="0"]')
        if 'none' in await g.evaluate("(document.querySelector('[data-k=\"초코0999\"]')||{style:{display:'none'}}).style.display"): await pick(g,'초코');await g.wait_for_timeout(400)
        await pick(g,'초코0999');await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");check('다시 고르면 새 번호로',len(F('999'))==1)
        # 카드가 퇴원으로 지워짐
        SRV['on']=False;await g.click('[data-a=cam]');await ready(g);await g.evaluate("CAM.sharp=false");await shot(g,1);await g.click('#done');await g.evaluate("CFG.tries=3");await pick(g,'콩이');await g.wait_for_function("SENT[0]&&SENT[0].st==='bad'")
        k=P.pop('h2');SRV['on']=True;n=len(F('88'));await again(g);await g.wait_for_function("Q.length===1");check('카드가 없어졌으면 안 보내고 돌려놓음',len(F('88'))==n and 'h2' not in P);P['h2']=k
        # 이어서 보내려는데 인터넷이 안 됨 → 그대로 남고, 되면 다시 보내기
        await g.click('#done');await g.wait_for_function("PT.st==='ok'");await g.evaluate("load(true)");await g.wait_for_function("!PT.p");SRV['on']=False;await g.click('[data-use="0"]');await g.evaluate("CFG.tries=3");await pick(g,'보리');await g.wait_for_function("SENT[0]&&SENT[0].st==='bad'")
        await g.evaluate("window.of=fetch;window.fetch=()=>Promise.reject(new TypeError('x'));0");await g.click('[data-re="0"]');await g.wait_for_timeout(200);check('인터넷이 끊기면 이유를 알리고 사진은 그대로','인터넷' in await g.evaluate("SENT[0].why") and len(await store(g))==1)
        SRV['on']=True;await g.evaluate("window.fetch=of;0");n=len(F('12345'));await g.click('[data-re="0"]');await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");check('다시 보내기',len(F('12345'))==n+1 and await store(g)==[])
        # ---- 장수 한도
        await g.click('[data-a=cam]');await ready(g);await g.evaluate("CAM.sharp=false");await shot(g,1);await g.evaluate("for(let i=0;i<79;i++)Q.push({...Q[0],id:'z'+i,q:null})")
        await g.click('#shot');await g.wait_for_timeout(200);check('80장이 차면 무엇을 해야 하는지 알림',await g.evaluate("Q.length")==80 and '보내거나 지워 주세요' in await toast(g))
        await g.click('#done');await pick(g,'보리');await g.wait_for_timeout(200);check('한 번에 40장까지',await g.evaluate("Q.length")==80 and '40장까지' in await toast(g));await g.evaluate("Q.splice(1)")
        # 다른 방에서 찍은 사진은 안 보이지만 지우지도 않음
        await g.evaluate("localStorage.roomCode='other-room'");await again(g);check('다른 방 사진은 섞이지 않음(지우지도 않음)',await g.evaluate("Q.length")==0 and len(await store(g))==1);await g.evaluate("localStorage.removeItem('roomCode')")
        # ---- 승인: 인터넷이 끊겨 확인 못 한 것으로는 안 지우고, 정말 풀렸을 때만 비움
        cnt="new Promise(r=>{const q=indexedDB.open('sbcam',1);q.onsuccess=()=>{const t=q.result.transaction('p').objectStore('p').count();t.onsuccess=()=>{q.result.close();r(t.result)}}})"
        I='http://127.0.0.1:8123/index.html'
        # 끊긴 것(cut)은 승인 화면 없이 그대로 열리고(12/26 · 자세한 것은 gate_t), 서버가 막은 것(deny)은 승인 화면이 떠요
        for d,n,w in (('cut','인터넷이 끊겨',"typeof OKD!=='undefined'&&OKD&&!$('#gate').classList.contains('open')"),('deny','읽기가 막혀',"$('#gate').classList.contains('open')")):
            NET['dev']=d;await g.goto(I,wait_until='domcontentloaded');await g.wait_for_function(w,timeout=15000);await g.wait_for_timeout(300);check(f'{n} 승인을 확인 못 한 것으로는 사진을 안 지움',await g.evaluate(cnt)==1)
        NET['dev']='ok';await g.goto(I,wait_until='domcontentloaded');await g.wait_for_function("typeof OKD!=='undefined'&&OKD",timeout=15000);await g.wait_for_timeout(300);check('승인된 기기에서 케어 노트를 열어도 그대로',await g.evaluate(cnt)==1)
        DB['devices']['UIDtest99ZZ']['ok']=False;await g.goto(I,wait_until='domcontentloaded');await g.wait_for_function("$('#gate').classList.contains('open')",timeout=15000);await g.wait_for_timeout(300);check('승인이 풀린 기기는 사진을 비움',await g.evaluate(cnt)==0)
        DB['devices']['UIDtest99ZZ']['ok']=True;await c.close()
        # ---- 저장소가 막힌 폰: 예전처럼 쓰되 분명히 알림
        c,g=await ctx("Object.defineProperty(window,'indexedDB',{value:{open(){throw new DOMException('x','SecurityError')}}})");await open_(g);await g.evaluate("CAM.sharp=false");await shot(g,1)
        check('보관 못 하면 바로 알림','보관하지 못했어요' in await toast(g));await g.click('#done');check('고르기 화면에도 경고',await g.evaluate("$('.kp').textContent.includes('닫으면 사라져요')"))
        await again(g);check('이때는 닫기 전에 붙잡음',[x[0] for x in g.dlg]==['beforeunload']);await g.evaluate("CAM.sharp=false");await shot(g,1);n=len(F('12345'));await g.click('#done');await pick(g,'보리');await g.wait_for_function("SENT[0]&&SENT[0].st==='ok'");check('그래도 보내기는 됨',len(F('12345'))==n+1);await c.close()
        c,g=await ctx("Object.defineProperty(window,'indexedDB',{value:{open(){return {}}}})");await open_(g);await g.evaluate("CAM.sharp=false");T="(async()=>{const t=performance.now();await shot();return performance.now()-t})()"
        t1=await g.evaluate(T);t2=await g.evaluate(T);check('저장소가 대답이 없어도 찍힘 · 두 번째부터는 안 기다림(%d → %d ms)'%(t1,t2),await g.evaluate("Q.length")==2 and t1<2300 and t2<600);await c.close()
        await b.close()
    print('errors',errs)
    print('ALL PASS' if ok and not errs else 'SOME FAILED');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
