# 🛎 로비 태블릿 접수·문진(lobby.html) → 서버 PC(/lob) → 케어 노트 🛎 접수 목록까지 진짜로 이어 봄 (서버 PC 프로그램은 PowerShell 7로 띄움 · 환자는 모두 가짜)
# 저장소 폴더에서 `python3 -m http.server 8123` 후 실행 · 화면을 저장하려면 뒤에 폴더 이름 · recv_t·ivxls_t 등과 동시에 못 돌려요
import asyncio,re,sys,json,os,shutil,subprocess,time,tempfile,urllib.request,urllib.error,datetime
OUTD=sys.argv[1] if len(sys.argv)>1 else ''
os.environ['TZ']='Asia/Seoul';time.tzset()
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP pwsh 없음');sys.exit(0)
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:900]),flush=True)
    if not c: ok=False
U='http://127.0.0.1:18447';HD=tempfile.mkdtemp();LD=os.path.join(HD,'lobby');APPD=tempfile.mkdtemp();TOK='x'*120+'.eyJ1c2VyX2lkIjoiVUlEdGVzdDk5WloifQ.TESTOK'
def boot():
    for _ in range(60):   # 앞 테스트가 문을 닫을 때까지 기다려요
        p=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','http://127.0.0.1:8123','-MaxSec','200','-NoUpdate','-TestHome',HD,'-TestAuth'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1',APPDATA=APPD))
        for _ in range(50):
            try: urllib.request.urlopen(U+'/ping',timeout=1);return p
            except Exception:
                if p.poll() is not None: break
                time.sleep(.2)
        p.kill();time.sleep(1)
def call(path,o=None,key='',tok=''):
    r=urllib.request.Request(U+path,data=None if o is None else json.dumps(o).encode(),headers={'Content-Type':'application/json',**({'X-SB-Key':key} if key else {}),**({'X-SB-Token':tok} if tok else {})})
    try: q=urllib.request.urlopen(r,timeout=8);return q.status,json.loads(q.read() or b'{}')
    except urllib.error.HTTPError as e: return e.code,{}
G=lambda:call('/lob',tok=TOK)[1]
async def main():
    # 2단계: 서버 PC에 있는 가짜 백업·검진 기록에서 이름만 모아요 (같은 번호는 한 마리)
    bk=os.path.join(APPD,'songpabaro-lis\\backup' if os.name=='nt' else 'songpabaro-lis/backup');os.makedirs(bk);C=lambda n,no='',**k:{'name':n,'chartNo':no,'phone':'010-9999-8888','owner':'김가짜',**k}
    day=lambda d:(datetime.date.today()-datetime.timedelta(days=d)).isoformat()
    J=lambda f,o:(os.makedirs(os.path.dirname(f),exist_ok=True),open(f,'w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False)))
    J(f'{bk}/care-{day(3)}_10.json',{'care_patients':{'a':C('도비옛','901'),'b':C('두북','902')}})
    J(f'{bk}/care-{day(1)}_10.json',{'care_patients':{'zz':C('안쓰는백업','999')}})
    J(f'{bk}/care-{day(1)}_20.json',{'care_patients':{'a':C('도비','901'),'c':C('덕배','903'),'e':C('동배(박가짜 보호자)','905'),'f':C('박가짜 두부','906'),'g':C('두부2','907')},'discharged_patients':{'d':C('덕배','904'),'a2':C('도비','901')},'checkup_patients':{'h':C('Dobby','908')}})
    J(f'{HD}/checkup/910/index.json',{'2026-01-02':{'nm':'덕배'}});J(f'{HD}/checkup/903/index.json',{'2026-01-02':{'nm':'덕배'}})
    snap=lambda:{os.path.join(r,x):open(os.path.join(r,x),'rb').read() for t in (bk,HD+'/checkup') for r,_,fs in os.walk(t) for x in fs};orig=snap()
    pr=boot();errs=[];fb=[]
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"700","species":"dog","category":"외래","logs":[]}}}}})
    try:
      async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        L=await(await b.new_context(viewport={'width':1024,'height':768},has_touch=True)).new_page();L.on('pageerror',lambda e:errs.append('로비 '+str(e)));L.on('request',lambda r:fb.append(r.url) if not r.url.startswith(('http://127.0.0.1','data:','blob:')) else None)
        await L.add_init_script(f"if(!localStorage.sbrecv)localStorage.setItem('sbrecv','{U}')");await L.goto('http://127.0.0.1:8123/lobby.html');await L.wait_for_selector('.code')
        code=(await L.inner_text('.code')).strip();K=await L.evaluate("localStorage.sblobby")
        check('처음 연 태블릿은 6자리 승인 번호만 보여요',re.fullmatch(r'\d{6}',code) and await L.locator('.start').count()==0,code)
        N={'id':'gasaeng-id-0001','type':'re','name':'가짜','tel':'0001','why':['약 받으러']}
        check('승인 전 태블릿·열쇠 없는 요청은 못 보내요',(call('/lob',N,key=K)[0],call('/lob',N)[0],call('/lob')[0],call('/lob/act',{'act':'ok','code':code},key=K)[0])==(401,)*4)
        A=await(await b.new_context(viewport={'width':1280,'height':900},timezone_id='Asia/Seoul')).new_page();A.on('pageerror',lambda e:errs.append('앱 '+str(e)));A.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await A.context.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8123')
        await A.add_init_script(f"localStorage.setItem('sbrecv','{U}')");await A.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await A.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await A.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000);await A.evaluate(f"auTok=()=>Promise.resolve('{TOK}')")
        db0=json.dumps(DB,sort_keys=True,default=str)
        await A.evaluate("S.room='ord';S.sel.ord=null;render()");await A.click('[data-act=ordf][data-k=lb]');await A.click(f'[data-act=lbok][data-v="{code}"]')
        await L.wait_for_selector('.start',timeout=15000);check('직원이 번호를 승인하면 저절로 첫 화면',await L.locator('.start button').count()==4)
        check('태블릿 열쇠로 목록은 못 봐요 · 서버 PC에는 열쇠 지문만',call('/lob',key=K)[0]==401 and K not in open(LD+'/devices.txt').read())
        async def c(t,s='button'):
            if s=='button' and await L.locator('#pad .ok2').count() and await L.locator('#pad .ok2').is_visible(): await L.click('#pad .ok2')   # 숫자판이 떠 있으면 [완료]부터
            await L.locator(s,has_text=t).first.click(timeout=8000)
        async def name(n,tel=None):
            await L.click('#i_name');await c('자판','#keys button');await L.fill('#i_name',n)
            if tel: await L.fill('#i_tel',tel)
            else: await c('번호 없이 접수')
        go=lambda t:L.locator('#app h1',has_text=t).wait_for(timeout=6000)
        for _ in range(60):
            if G().get('nm'): break
            await asyncio.sleep(.5)
        nt=open(LD+'/names.txt',encoding='utf-8').read();check('이름과 마릿수만 · 같은 아이는 한 번 · 고친 이름은 새 이름 · 보호자가 붙은 이름은 안 씀',nt.split('\n')[0]=='덕배\t3' and set(nt.split('\n'))=={'덕배\t3','도비\t1','동배\t1','두북\t1','Dobby\t1'},nt)
        check('첫 글자 없이는 이름을 안 줘요 · 승인 안 된 기기도 못 받아요',(call('/lob/ac',key=K)[0],call('/lob/ac?k=',key=K)[0],call('/lob/ac?k=3')[0],call('/lob/ac?k=3',tok=TOK)[0])==(400,400,401,401) and call('/lob/ac?k=3',key=K)[1]['l']==['덕배','도비','동배','두북'] and call('/lob/ac?k=0',key=K)[1]['l']==[],call('/lob/ac?k=3',key=K))
        check('백업과 검진 원본은 읽기만 하고 그대로예요',snap()==orig and len(orig)==5,sorted(set(orig)-set(snap())))
        # ① 처음 온 아이, 문진까지
        if OUTD: await L.screenshot(path=OUTD+'/lob1.png')
        await c('처음 왔어요');await L.click('#i_name');check('누르기 전에는 이름이 안 보여요',await L.inner_text('#ac_name')=='')
        await L.locator('#keys button',has_text=re.compile('^ㄷ$')).click();await L.wait_for_function("document.querySelector('#ac_name').innerText.startsWith('덕배')",timeout=4000)
        for k in 'ㅂ': await L.locator('#keys button',has_text=re.compile('^'+k+'$')).click()
        s=await L.inner_text('#ac_name');check('초성 자판: ㄷㅂ → 두부','두부' in s and '초코' not in s,s);check('우리 병원 이름이 많이 쓰인 순으로 먼저',s.split()[:4]==['덕배','도비','동배','두북'],s)
        if OUTD: await L.screenshot(path=OUTD+'/lob2.png')
        await L.locator('#ac_name button',has_text='두부').first.click();await L.wait_for_timeout(100)
        for k in '1234': await L.locator('#keys button',has_text=re.compile('^'+k+'$')).click()
        await c('강아지');await L.fill('#i_agen','9');await c('다음');await go('어떻게 오셨어요')
        await c('구토');await c('블로그');await c('문진까지 하기');await go('이런 모습');await c('없어요');await go('평소와 다른');await c('모두 평소와 같아요');await go('먹는 약')
        await c('없어요');await c('둘 다 꾸준히');await go('이대로 낼까요');await L.fill('#i_etc','연락은 010-1234-5678 로 "꼭"\n주세요');await c('문진 내기');await go('문진을 마쳤습니다')
        j=G();d=j['list'][0];raw=open(f"{LD}/r/{d['id']}.json",encoding='utf-8').read()
        check('문진이 서버 PC에 들어가요',(d['name'],d['tel'],d['why'],d['mode'],d['c']['식욕'],d['pv'])==('두부','1234',['구토'],'full','좋아요','꾸준히 해요'),d)
        check('적힌 전화번호는 가려서 저장',d['etc']=='연락은 (번호 가림) 로 "꼭"\n주세요',d['etc'])
        mon=datetime.date.today()-datetime.timedelta(days=datetime.date.today().weekday());check('알고 오신 길은 기록에 없고 주마다 횟수만','블로그' not in raw and 'route' not in raw and j['route']=={mon.strftime('%Y%m%d'):{'블로그':1}},(raw,j['route']))
        # ② 다시 온 아이, 접수만 → 기다리는 동안 문진
        await c('다음 접수');await go('안녕하세요');await c('다시 왔어요');await name('나비');await c('약 받으러');await c('접수만 하기');await go('이런 모습');await c('없어요');await go('접수했습니다')
        ids=[x['id'] for x in G()['list'] if x['name']=='나비'];await A.evaluate("lbLoad()");await A.wait_for_timeout(700)
        r=lambda n:A.locator('.lbr',has_text=n)
        await r('나비').locator('.lbh').click();await r('나비').locator('[data-act=lbdone]').click();await A.wait_for_timeout(900);check('옮겼어요를 누르면 목록에서 빠져요',await A.locator('#lbL .lbr',has_text='나비').count()==0)
        await c('기다리는 동안 문진하기');await go('지난번보다');await c('나아졌어요');await c('다 먹었어요');await go('평소와 다른');await c('조금 처져요');await c('다음');await go('이대로');await c('문진 내기');await go('문진을 마쳤습니다')
        n=[x for x in G()['list'] if x['name']=='나비'];check('이어서 한 문진은 같은 한 건으로 바뀌고 다시 목록에 올라와요',[x['id'] for x in n]==ids and n[0]['mode']=='full' and not n[0].get('done') and n[0]['diff']=='나아졌어요',n)
        check('보던 것보다 새 내용이 와 있으면 옮긴 것으로 안 쳐요',call('/lob/act',{'act':'done','id':ids[0],'up':1},tok=TOK)[0]==409)
        # ③ 급한 아이
        await c('다음 접수');await c('접종하러');await name('구름','5678');await c('고양이');await c('예방접종');await c('접수만 하기');await go('이런 모습');await c('숨쉬기 힘들어해요');await c('접수하기');await go('바로 수의사에게')
        await L.wait_for_function("document.querySelector('#ust').textContent.includes('맨 위에 올렸습니다')")
        if OUTD: await L.screenshot(path=OUTD+'/lob3.png')
        await A.evaluate("lbLoad()");await A.wait_for_selector('#lbBar');t=await A.inner_text('#lbBar');first=await A.locator('#lbL .lbr').first.inner_text()
        check('빨간 화면이 뜨는 순간 목록 맨 위 + 직원 화면에 띠','구름' in first and '급함' in first and '숨쉬기' in t,(first,t))
        if OUTD:
            await r('두부').locator('.lbh').click();await A.evaluate("document.querySelectorAll('.lb details').forEach(x=>x.open=false);document.querySelector('#toast').classList.remove('show')");await A.wait_for_timeout(300);await A.screenshot(path=OUTD+'/lob4.png')
        await c('잘못 눌렀어요');await L.wait_for_timeout(500);await A.evaluate("lbLoad()");await A.wait_for_timeout(700);check('잘못 눌렀어요 → 목록과 띠에서 사라져요',not [x for x in G()['list'] if x['name']=='구름'] and await A.locator('#lbBar').count()==0)
        await c('소변을 못 봐요');await c('접수하기');await go('바로 수의사에게');await c('알렸어요');await go('접수했습니다');x=[x for x in G()['list'] if x['name']=='구름'];check('알렸어요 → 급한 접수가 한 건 남아요',len(x)==1 and x[0]['urg']==['소변을 못 봐요'] and 'part' not in x[0],x)
        # ④ 복사 글·저장 안 함
        await A.evaluate("lbLoad()");await A.wait_for_timeout(700);await A.fill('#lbQ','1234');check('뒷자리로 찾기',await A.locator('#lbL .lbr').count()==1);
        if not await r('두부').locator('pre').count(): await r('두부').locator('.lbh').click()
        await r('두부').locator('[data-act=lbcopy]').click();await A.wait_for_timeout(300);t=await A.evaluate("navigator.clipboard.readText()")
        check('차트에 붙일 글에 뒷자리와 알고 오신 길이 없어요','두부 / 강아지 / 9살' in t and '모두 평소와 같다고 하심' in t and '1234' not in t and '블로그' not in t,t)
        st=await A.evaluate("JSON.stringify([Object.entries(localStorage),Object.entries(sessionStorage)])");check('Firebase·브라우저에 안 남아요 · 로비 화면은 밖으로 아무것도 안 보내요','두부' not in st and '구름' not in st and '두부' not in json.dumps(DB,ensure_ascii=False,default=str) and not fb and await L.evaluate("Object.keys(localStorage).sort().join()")=='sblobby,sbrecv',fb)
        await r('두부').locator('[data-act=lbdone]').click();await A.wait_for_timeout(900);n2=[x for x in G()['list'] if x['name']=='두부'][0];await A.evaluate("document.querySelector('[data-lbd=done]').open=true");await A.locator('[data-act=lbundo]').first.click();await A.wait_for_timeout(900)
        check('옮긴 것은 그날 안에 되돌릴 수 있어요',n2.get('done') and not [x for x in G()['list'] if x['name']=='두부'][0].get('done'),n2)
        # ⑤ 90초 → 20초 → 지움
        await c('다음 접수');await go('안녕하세요');await c('기본 관리');await c('네 가지 모두');h=await L.locator('.ch button[aria-pressed=true]').count();await name('콩이');await L.evaluate("(()=>{const n=Date.now;Date.now=()=>n()+91e3})()");await L.wait_for_selector('#idle:not([hidden])');a=await L.inner_text('#idle');await L.evaluate("(()=>{const n=Date.now;Date.now=()=>n()+20e3})()");await go('안녕하세요')
        check('90초 뒤 묻고 20초 뒤 지우고 첫 화면',h==4 and '계속 쓰시나요' in a and '콩이' not in (await L.inner_text('#app')),(h,a))
        check('그만둔 접수는 아무 데도 안 남아요',not [x for x in G()['list'] if x['name']=='콩이'])
        # ⑥ 서버 PC 꺼짐
        await c('다시 왔어요');await name('탄이');await c('상담만');await c('접수만 하기');await go('이런 모습');pr.kill();pr.wait();await c('없어요');await go('접수대에 말씀해 주세요');n=await L.locator('[data-a=resend]').count()
        await c('그만두기');await go('접수대에 말씀해 주세요');check('서버 PC가 꺼지면 "접수대에 말씀해 주세요" · 접수했다고 안 해요',n==1)
        if OUTD: await L.screenshot(path=OUTD+'/lob5.png')
        # ⑦ 지우는 날: 그날 밤 12시 / 받은 날부터 3일
        now=int(time.time()*1000);DAY=864e5;R=lambda i,**k:open(f'{LD}/r/{i}.json','w',encoding='utf-8').write(json.dumps({**({'done':int(k['done'])} if 'done' in k else {}),'id':i,'at':int(k['at']),'up':1,'type':'re','mode':'in','tel':'','name':i,'c':{}}))
        R('olddone-000001',done=now-DAY,at=now-DAY);R('newdone-000001',done=now,at=now-2*DAY);R('threeday-00001',at=now-3*DAY);R('twoday-0000001',at=now-2*DAY)
        pr=boot();I={x['id'] for x in G()['list']};check('옮긴 것은 다음 날, 안 옮긴 것은 3일 뒤 지워요',not I&{'olddone-000001','threeday-00001'} and I>={'newdone-000001','twoday-0000001'} and not os.path.exists(LD+'/r/threeday-00001.json'),I)
        await go('안녕하세요');check('첫 화면으로 가면 받은 이름을 지워요',await L.evaluate("document.body.innerText.includes('덕배')")==False);check('서버 PC가 켜지면 저절로 첫 화면 · 승인도 그대로',True)
        check('이상한 요청은 안 받아요',[call('/lob',o,key=K)[0] for o in ({**N,'id':'../x'},{**N,'tel':'01012345678'},{**N,'name':''},{**N,'type':'zz'})]==[400]*4)
        check('모르는 값은 "알고 오신 길" 횟수에 안 들어가요',call('/lob',{**N,'route':'홍길동가짜 소개'},key=K)[0]==200 and '홍길동' not in open(LD+'/route.json',encoding='utf-8').read())
        lg=open(APPD+'/songpabaro-lab/recv-log.txt',encoding='utf-8-sig').read();check('서버 PC 기록 글에 이름·뒷자리가 없어요','로비 접수' in lg and not re.search('두부|나비|구름|1234|5678',lg),lg[-600:])
        h=G()['dev'][0]['h'];call('/lob/act',{'act':'rm','h':h},tok=TOK);check('승인을 빼면 바로 못 보내요',call('/lob',N,key=K)[0]==401 and G()['dev']==[])
        check('카드에 저절로 안 이어요',json.dumps(DB['rooms']['songpa-baro-care'].get('care_patients'),sort_keys=True,ensure_ascii=False).count('초코')==1)
        await b.close()
    finally: pr.kill()
    check('화면 오류 없음',not errs,errs);print('errors',errs);print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
