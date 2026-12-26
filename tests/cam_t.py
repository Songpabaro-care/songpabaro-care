# 📸 케어 사진 가벼운 화면(cam.html): 방 전체를 안 읽음 · 카메라 먼저 · 이름·번호만 읽기 · 고르면 서버 PC로 · 번호 바뀜/지워짐/승인 풀림/실패 재시도
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
READ={'n':0,'b':0};DENY={'on':False}
async def h3(route):
    r=route.request;m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',r.url)
    if 'photo.baroah' in r.url: return await route.abort()
    if m and r.method=='GET':
        path=m.group(1);LOG.append('GET '+path)
        if DENY['on']: return await route.fulfill(status=401,json={'error':'Permission denied'})
        v=get(path)
        if 'shallow=true' in r.url and isinstance(v,dict): v={k:True for k in v}
        b=json.dumps(v,ensure_ascii=False);READ['n']+=1;READ['b']+=len(b.encode())
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=b)
    return await handle2(route)
R='songpa-baro-care'
def card(i,n,no,**k): return {"id":i,"name":n,"chartNo":no,"species":"dog","category":"입원","logs":[{"id":f"l{j}","text":"기록 "*40} for j in range(60)],**k}
async def main():
    P={f"h{i}":card(f"h{i}",f"환축{i}",f"00{1000+i}") for i in range(40)}
    P["h1"]=card("h1","보리","0012345");P["h2"]=card("h2","콩이","0099",species="cat",category="호텔");P["x"]={"ph":{"t":1,"n":1}}
    DB.update({"rooms":{R:{"care_patients":P,"checkup_patients":{"c1":card("c1","초코","0777")},"chat":{"a":"긴 채팅 "*5000}}}})
    whole=len(json.dumps(DB["rooms"][R],ensure_ascii=False).encode());ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        async def ctx(ini="localStorage.setItem('sbok','1');localStorage.setItem('sbauth','{\"uid\":\"UIDtest99ZZ\",\"rt\":\"R\"}')"):
            c=await b.new_context(viewport={'width':390,'height':800},permissions=['camera'],has_touch=True,is_mobile=True)
            await c.add_init_script("if(!sessionStorage.i){sessionStorage.i=1;"+ini+"}");await c.route(re.compile(r'https://.*(googleapis|firebasedatabase|photo\.baroah)'),h3)
            g=await c.new_page();g.on('pageerror',lambda e:errs.append(str(e)));return c,g
        U='http://127.0.0.1:8123/cam.html'
        unlock=lambda:pg.wait_for_function("Date.now()>LOCK")   # 화면이 막 바뀐 0.7초(보낸 뒤 1초) 동안은 환축 버튼을 안 받아요
        c,pg=await ctx();await pg.goto(U);await pg.wait_for_function("$('#v').videoWidth>0",timeout=8000)
        await pg.wait_for_timeout(300)
        check('카메라가 바로 켜짐 · 그때까지 방은 안 읽음',READ['n']==0 and await pg.evaluate("$('#msg').style.display==='none'"))
        bx=await pg.evaluate("(()=>{const r=$('#shot').getBoundingClientRect();return [r.bottom,innerHeight]})()")
        check('촬영 버튼이 아래 바(48px) 위',bx[0]<=bx[1]-48)
        await pg.evaluate("CFG.gap=60;CFG.tries=8")
        for i in range(3):
            await pg.click('#shot');await pg.wait_for_function(f"Q.length==={i+1}&&!CAM.busy",timeout=9000)
        d=await pg.evaluate("(async()=>{const m=await createImageBitmap(Q[0].b);return [m.width,m.height,Q[0].b.type]})()")
        check('긴 변 1600 이하 JPEG',max(d[:2])<=1600 and d[2]=='image/jpeg')
        await pg.screenshot(path='/tmp/cam1.png')
        await pg.click('#done');await pg.wait_for_function("PT.st==='ok'",timeout=9000)
        check('고르는 동안 카메라 꺼짐',await pg.evaluate("CAM.st===null"))
        check('환축 41+검진 1 표시, 이름 없는 조각은 숨김',await pg.evaluate("document.querySelectorAll('[data-to]').length")==41)
        check('방 전체·채팅·기록을 안 읽음',not any(re.search(r'GET /rooms/[^/]+$|/chat|/logs',x) for x in LOG))
        print('   처음 읽은 양',READ,'· 방 전체',whole);check('처음 읽은 양이 방 전체의 2% 미만',READ['b']<whole*.02)
        await pg.fill('#q','보리');check('이름 찾기',await pg.evaluate("[...document.querySelectorAll('[data-to]')].filter(b=>b.style.display!=='none').length")==1)
        check('찍은 3장이 처음부터 모두 골라져 있음 · 환축 버튼도 바로 눌림',await pg.evaluate("Q.every(x=>x.use)&&document.querySelectorAll('.ph.on').length===3&&[...document.querySelectorAll('[data-to]')].every(b=>!b.disabled)&&$('#pk').textContent.includes('보낼 사진 3/3장')"))
        await pg.click('[data-use="2"]');await pg.screenshot(path='/tmp/cam2.png');check('누르면 빠짐',await pg.evaluate("Q.map(x=>+x.use).join('')")=='110')
        await unlock();await pg.click('[data-to][data-k^="보리"]');await pg.wait_for_function("SENT[0]&&SENT[0].st==='ok'",timeout=9000)
        await pg.wait_for_timeout(300)
        check('고른 2장만 보리 번호로 서버 PC에',len(SRV['files'].get('12345',{}))==2 and await pg.evaluate("Q.length")==1)
        check('이름·순번도 같이 감',[m[0] for m in SRV['meta']]==['보리','보리'] and all(m[1] for m in SRV['meta']))
        ph=get(f'/rooms/{R}/care_patients/h1/ph');check('카드에 📷 2장만 기록, 다른 내용은 그대로',ph['n']==2 and len(P['h1']['logs'])==60 and P['h1']['name']=='보리')
        check('뺐던 사진은 다음 아이 것이라 다시 골라져 있음',await pg.evaluate("Q[0].use"))
        # 번호가 그사이 바뀜 → 안 보내고 알림, 다시 누르면 새 번호로
        P['h2']['chartNo']='0088';await unlock();await pg.fill('#q','');await pg.click('[data-to][data-k^="콩이"]');await pg.wait_for_timeout(500)
        check('번호 바뀜 → 멈추고 알림',await pg.evaluate("Q.length===1&&$('#toast').textContent.includes('바뀌었어요')&&!!document.querySelector('[data-k=\"콩이0088\"]')") and '99' not in SRV['files'])
        # 서버 PC 꺼짐 → 실패 표시 → 다시 보내기
        SRV['on']=False;await pg.click('[data-k="콩이0088"]');await pg.wait_for_function("SENT[0].st==='bad'",timeout=9000)
        check('서버 PC 꺼짐 → 이유 표시, 사진 안 잃음',await pg.evaluate("SENT[0].why.includes('서버 PC')&&!!SENT[0].L[0].b&&!!document.querySelector('[data-re]')"))
        check('올린 칸 비움',not (get(f'/labx/{R}/dpu') or {}))
        await pg.screenshot(path='/tmp/cam3.png')
        SRV['on']=True;await pg.click('[data-re="0"]');await pg.wait_for_function("SENT[0].st==='ok'",timeout=9000);check('다시 보내기',len(SRV['files'].get('88',{}))==1)
        # 지워진 카드 → 안 보내고 조각도 안 만듦
        await pg.click('[data-a=cam]');await pg.wait_for_function("$('#v').videoWidth>0&&!!CAM.st",timeout=8000);await pg.click('#shot');await pg.wait_for_function("Q.length===1&&!CAM.busy",timeout=9000)
        del P['h5'];await pg.click('#done');await unlock();await pg.click('[data-k^="환축5"]');await pg.wait_for_timeout(500)
        check('지워진 카드 → 알림, 조각 안 생김',await pg.evaluate("Q.length===1&&$('#toast').textContent.includes('지워졌')") and 'h5' not in P)
        # 규칙이 labx를 막으면 dpq
        ARCH['mode']='deny';await pg.click('[data-k^="초코"]');await pg.wait_for_function("SENT[0].p.n==='초코'&&SENT[0].st==='ok'",timeout=9000);ARCH['mode']='ok'
        check('labx 막힘 → 방 dpq로',len(SRV['files'].get('777',{}))==1 and any('PHOTO-PUT /rooms/' in x for x in LOG))
        # 두 번째 열기: 기억해 둔 이름을 써서 훨씬 덜 읽음
        READ.update(n=0,b=0);pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await pg.goto(U);await pg.wait_for_timeout(500);await pg.click('#done');await pg.wait_for_function("PT.st==='ok'",timeout=9000)
        print('   두 번째 읽은 양',READ);check('두 번째는 요청 2번 + 이름 없는 조각 확인 4번뿐',READ['n']<=6)
        # 승인 풀림
        DENY['on']=True;await pg.evaluate("load(true)");await pg.wait_for_timeout(400)
        check('승인 풀림',await pg.evaluate("PT.st")=='auth');DENY['on']=False;await c.close()
        # 승인 안 된 기기 → 케어 노트 승인 화면으로, 새 로그인은 안 만듦
        c,pg=await ctx("0");await pg.goto(U);await pg.wait_for_url('**/index.html**',timeout=9000);check('승인 전 기기 → 케어 노트로',True);await c.close()
        # 카메라 거절
        c,pg=await ctx();await c.add_init_script("navigator.mediaDevices.getUserMedia=()=>Promise.reject(new DOMException('x','NotAllowedError'))")
        await pg.goto(U);await pg.wait_for_timeout(400);check('카메라 거절 → 안내와 기본 카메라 버튼',await pg.evaluate("$('#msg').textContent.includes('허용')&&!!$('#msg input[type=file]')"));await c.close()
        # ✨ 선명: 촬영 기능이 멈춰도 사진은 남고 버튼은 그대로(예전엔 한 번 실패하면 버튼이 사라졌어요 · 자세한 것은 camsharp_t)
        c,pg=await ctx();await pg.goto(U);await pg.wait_for_function("$('#v').videoWidth>0",timeout=8000)
        await pg.evaluate("()=>{CFG.sharpMs=200;CAM.sharp=true;window.ImageCapture=class{takePhoto(){return new Promise(()=>{})}}}");await pg.click('#shot')
        await pg.wait_for_function("Q.length===1&&!CAM.busy&&!!CAM.st&&$('#v').videoWidth>0",timeout=9000);check('선명 촬영이 멈춰도 사진은 찍히고 ✨ 버튼은 그대로',await pg.evaluate("CAM.sharp===true&&$('[data-a=sharp]').getAttribute('aria-pressed')==='true'"))
        await pg.evaluate("()=>{CAM.sharp=true;window.ImageCapture=class{async takePhoto(){const k=document.createElement('canvas');k.width=4000;k.height=3000;const g=k.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,4000,3000);g.fillStyle='#333';for(let y=0;y<3000;y+=60)for(let x=y/60%2*60;x<4000;x+=120)g.fillRect(x,y,60,60);return new Promise(r=>k.toBlob(r,'image/jpeg'))}}}");await pg.click('#shot')
        await pg.wait_for_function("Q.length===2&&!CAM.busy",timeout=9000);w=await pg.evaluate("(async()=>{const m=await createImageBitmap(Q[1].b);return [m.width,m.height]})()");check('선명 촬영 4000px → 1600px',w==[1600,1200] and await pg.evaluate("CAM.inf.how==='✨ 사진 기능'"))
        print('errors',errs);ok=ok and not errs;await b.close()
    sys.exit(0 if ok else 1)
asyncio.run(main())
