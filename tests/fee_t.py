# 💰 수가표: 처치내역 엑셀 → 금액 초안(체중 구간별) → [확인]한 것만 서버 PC(/fee) → 새 엑셀은 다른 것만 · 손으로 넣기 · 묶음 · 체중으로 찾기 (서버 PC 프로그램은 PowerShell 7로 진짜 띄움 · 항목·금액은 모두 가짜)
# 저장소 폴더에서 `python3 -m http.server 8123` 후 실행 · 화면을 저장하려면 뒤에 폴더 이름 · recv_t·ivxls_t·lobby_t와 동시에 못 돌려요
import asyncio,re,sys,json,os,shutil,subprocess,time,tempfile,urllib.request,urllib.error
OUTD=sys.argv[1] if len(sys.argv)>1 else ''
sys.argv=sys.argv[:1]
src=open('tests/ivxls_t.py',encoding='utf-8').read().split("\nOWN='홍길동가짜'")[0];exec(src)
pw='/tmp/pwsh7/pwsh' if os.path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
if not pw: print('SKIP pwsh 없음');sys.exit(0)
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:900]),flush=True)
    if not c: ok=False
U='http://127.0.0.1:18447';HD=tempfile.mkdtemp();FF=os.path.join(HD,'fee','fee.jsonl')
def jwt(uid):
    e=lambda d:base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
    return e({'alg':'none'})+'.'+e({'user_id':uid})+'.'+'x'*60+'TESTOK'
ADM,STF=jwt('UIDtest99ZZ'),jwt('NOADMtest99ZZ')
def boot():
    for _ in range(60):   # 앞 테스트가 문을 닫을 때까지 기다려요
        p=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix',U+'/','-Origin','http://127.0.0.1:8123','-MaxSec','200','-NoUpdate','-TestHome',HD,'-TestAuth'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=dict(os.environ,DOTNET_SYSTEM_GLOBALIZATION_INVARIANT='1'))
        for _ in range(50):
            try: urllib.request.urlopen(U+'/ping',timeout=1);return p
            except Exception:
                if p.poll() is not None: break
                time.sleep(.2)
        p.kill();time.sleep(1)
def call(body=None,tok=ADM):
    r=urllib.request.Request(U+'/fee',data=None if body is None else body.encode(),headers={'X-SB-Token':tok} if tok else {})
    try: q=urllib.request.urlopen(r,timeout=8);return q.status,json.loads(q.read())
    except urllib.error.HTTPError as e: return e.code,{}
H0=['선택','고객번호','','','동물번호','동물명','나이','성별','종','품종','작성일자','작성시간','TX','Qty','Unit','Price/1','Total Price','Sign','상태']
OWN,TEL,VET='홍길동가짜','010-0000-1234','가짜담당'
def T(no,d,n,p,q='1',st='정상'): return ['False','40'+str(no),OWN,TEL,str(no),'초코','10년','Male','Canine','푸들',d,'13:31:08',n,q,'회',p,p,VET,st]
CBC,CHEM,XR,ECHO,OLD='검사-혈액(혈구)-CBC','검사-혈액(혈청)-Chemistry(항목당)','검사-X-ray-흉부','검사-초음파-심장(재진)','검사-옛날검사'
A=[T(7100+i,D(300-i),CBC,'20,000') for i in range(40)]+[T(7200+i,D(60-i),CBC,'22,000') for i in range(30)]          # 옛 값이 더 많아도 최근 30번의 값
A+=[T(7300+i,D(40-i),CHEM,'3,000','6') for i in range(6)]
A+=[T(7400+i,D(50-i),XR+'(~10kg)','11,000') for i in range(5)]+[T(7410+i,D(50-i),XR+'(10kg~20kg)',p) for i,p in enumerate(['12,000','12,000','13,000'])]+[T(7420,D(20),XR+'(20kg이상)','15,000')]
A+=[T(7500+i,D(30-i),ECHO.replace('재진','재진,~10kg'),'40,000') for i in range(5)]
A+=[T(7600+i,D(700-i),OLD,'9,000') for i in range(5)]+[T(7610,D(3),'검사-희귀검사','7,000')]*2+[T(7611,D(3),f'{OWN} 상담','5,000')]*6+[T(7612+i,D(3),'검사-공짜','0') for i in range(5)]
F1=xlsx('비밀이름.xlsx',[H0]+A);F2=xlsx('b.xlsx',[H0]+[T(8000+i,D(9),CBC,'25,000') for i in range(6)]+[T(8100+i,D(9),CHEM,'3,000','6') for i in range(6)]);NP=xlsx('n.xlsx',[['동물번호','일자','TX']]+[['1',D(i),CBC] for i in range(5)])
async def main():
    pr=boot();errs=[];out=[]
    try:
      check('서버: 승인 안 된 기기는 못 보고, 관리자가 아니면 못 바꿔요',(call(tok='')[0],call('p\tA\t\t1000','')[0],call('p\tA\t\t1000',STF)[0],call(tok=STF)[1].get('adm'),call()[1].get('adm'))==(401,401,403,False,True))
      bad=['p\tA\t\t0','p\tA\t\t-5','p\tA\t\t1,000','p\tA\t10\t1000','p\tA\t~\t1000','p\t\t\t1000','p\tA"\t\t1000','p\t전화 010-0000-1234\t\t1000','p\t번호 123456\t\t1000','z\tA\t\t1000','p\tA\t\t1000\t9','g\tB\tA','g\tB\tA|0','d\tA']
      check('서버: 모양이 다르면 400, 한 줄이라도 틀리면 아무것도 안 적어요',[call(x)[0] for x in bad]==[400]*len(bad) and call('p\tA\t\t1000\n'+bad[0])[0]==400 and not os.path.exists(FF))
      DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"7100","species":"dog","category":"외래","logs":[]}}}}})
      async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w,h,tok):
            cx=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2 if OUTD else 1,timezone_id='Asia/Seoul');g=await cx.new_page();g.on('pageerror',lambda e:errs.append(str(e)));g.dl=[]
            g.on('dialog',lambda d:(g.dl.append(d.message),asyncio.ensure_future(d.accept())));g.on('request',lambda r:out.append((r.method,r.url,r.post_data or '')) if r.method!='GET' else None)
            await g.add_init_script(f"localStorage.setItem('sbrecv','{U}')");await g.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            await g.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await g.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000);await g.evaluate(f"auTok=()=>Promise.resolve('{tok}')");return g
        G=await op(1280,900,ADM);ST=lambda:G.evaluate("JSON.stringify([Object.entries(localStorage),Object.entries(sessionStorage)])");st0=await ST()
        shot=lambda g,n:g.screenshot(path=f'{OUTD}/{n}.png') if OUTD else asyncio.sleep(0)
        idle=lambda g=G:g.wait_for_function("PRC.ok&&!XL.busy",timeout=20000)
        card=lambda n,g=G:g.locator(f'.prccd[data-prcn="{n}"]')
        async def pick(f): await G.set_input_files('#xtF',f);await idle()
        await G.evaluate("prcOpen()");await idle();check('처음은 빈 수가표','아직 확인한 금액이 없어요' in await G.inner_text('#cmS'))
        await pick(NP);check('가격 칸이 없는 엑셀은 알려요','가격 칸이 없어요' in await G.inner_text('#cmS'))
        await pick(F1);d=await G.evaluate("Object.fromEntries([...PRC.d].map(([k,x])=>[k,[x.p,x.c,x.a.length,x.o]]))")
        check('초안: 체중 구간별 · 최근 30번의 흔한 값 · 오래된 것 표시 · 0원은 금액 없음',d=={CBC+'\t':[22000,70,1,0],CHEM+'\t':[3000,6,1,0],XR+'\t~10':[11000,5,1,0],XR+'\t10~20':[12000,3,2,0],XR+'\t20~':[15000,1,1,0],ECHO+'\t~10':[40000,5,1,0],OLD+'\t':[9000,5,1,1],'검사-공짜\t':[None,5,0,0]},d)
        t=await G.inner_text('#cmS');h=await G.inner_html('#cmS')
        check('초안이라고 쓰고, 이름·번호·날짜·드문 항목은 없어요','초안이에요' in t and '1가지는 안 보여' in t and not [w for w in ('초코',OWN,TEL,VET,'비밀이름','희귀','7100','407100',D(3),D(60)) if w in h],t[:400])
        check('아직 서버 PC에 아무것도 안 갔어요',not os.path.exists(FF))
        await G.evaluate("document.querySelectorAll('.toast').forEach(x=>x.classList.remove('on','show'))");await shot(G,'fee1')
        c=card(XR);await c.locator('[data-act=prcalt]',has_text='13,000').click();check('다른 값을 누르면 칸에 들어가요',await c.locator('input').nth(1).input_value()=='13,000')
        await c.locator('input').nth(2).fill('만오천');await c.locator('[data-act=prcok]').click();await G.wait_for_timeout(200);check('숫자가 아니면 안 보내요',not os.path.exists(FF))
        await c.locator('input').nth(2).fill('15,500');await c.locator('[data-act=prcok]').click();await G.wait_for_function("PRC.v.size===3");await idle()
        L=[json.loads(x) for x in open(FF,encoding='utf-8').read().split()];check('[확인]을 누른 항목만 서버 PC에 · 항목·구간·금액·시각만',[(x['n'],x['w'],x['p']) for x in L]==[(XR,'~10',11000),(XR,'10~20',13000),(XR,'20~',15500)] and all(set(x)=={'k','n','w','p','at'} for x in L),L)
        check('확인한 항목은 확인 전에서 빠져요',await card(XR).count()==0)
        await G.click('[data-act=prcall]');await G.wait_for_function("PRC.v.size===6");await idle();check('금액이 늘 같던 것만 한꺼번에(오래된 것·금액 없는 것은 빼고) · 먼저 물어봐요',sorted(x for x in await G.evaluate("prcN('new').map(x=>x.n)"))==sorted([OLD,'검사-공짜']) and '3개' in G.dl[-1],G.dl)
        # 찾기·체중
        await G.click('[data-act=prctab][data-v=ok]');await G.fill('#prcQ','x-ray');check('찾기',await G.locator('.prccd').count()==1);await G.fill('#prcKg','15')
        check('체중에 맞는 구간','13,000원' in await card(XR).locator('.prchit').inner_text());await G.fill('#prcKg','10');t=await card(XR).locator('.prchit').inner_text();check('경계 체중은 고르지 않고 둘 다','11,000원' in t and '13,000원' in t and '경계' in t,t)
        r=await G.evaluate(f"[prcFind({json.dumps(XR)},25),prcFind({json.dumps(XR)},0),prcFind({json.dumps(ECHO)},30),prcFind('없음',5),prcFind({json.dumps(CBC)},0)]");check('prcFind',r==[{'p':15500,'w':'20~'},{'need':1},None,None,{'p':22000}],r)
        check('체중 구간 읽기',await G.evaluate("['a(~10kg)','a(재진,10kg~20kg)','a(30kG~)','a(20kg이상)','a(5kg 미만)','a(3컷)','a(5kg이상 1kg당)','a'].map(prcW)")==['~10','10~20','30~','20~','~5','','',''])
        await shot(G,'fee2');await G.fill('#prcQ','');await G.fill('#prcKg','')
        # 손으로 넣기·고치기·빼기
        await G.click('[data-act=prcadd]');await G.fill('#prcAn','전화 010-0000-1234');await G.fill('#prcAp','1000');await G.click('[data-act=prcaddok]');await G.wait_for_timeout(200);check('전화번호가 든 이름은 안 넣어요',await G.evaluate("PRC.v.size")==6)
        await G.fill('#prcAn','검사-<b>가짜</b>');await G.fill('#prcAa','20');await G.fill('#prcAb','10');await G.click('[data-act=prcaddok]');await G.wait_for_timeout(200);check('체중 순서가 틀리면 안 넣어요',await G.evaluate("PRC.v.size")==6)
        await G.fill('#prcAb','30');await G.click('[data-act=prcaddok]');await G.wait_for_function("PRC.v.size===7");await idle();check('손으로 넣기 · 글자 그대로 보여요',await G.locator('.prccd .prch b',has_text='<b>가짜</b>').count()==1)
        c=card('검사-<b>가짜</b>');await c.locator('[data-act=prcedit]').click();await c.locator('input').fill('2000');await c.locator('[data-act=prcok]').click();await G.wait_for_function("[...PRC.v.values()].some(x=>x.p===2000)");await idle()
        await c.locator('[data-act=prcedit]').click();await c.locator('[data-act=prcdel]').click();await G.wait_for_function("PRC.v.size===6");await idle();check('고치기·빼기 · 예전 줄은 파일에 남아요',open(FF,encoding='utf-8').read().count('가짜')==3)
        # 묶음
        await G.click('[data-act=prctab][data-v=set]');await G.click('[data-act=prcsnew]');await G.fill('#prcSn','혈액검사');await G.fill('#prcSq','cbc');await G.click('[data-act=prcsadd]');await G.fill('#prcSq','chem');await G.click('[data-act=prcsadd]')
        for _ in range(9): await G.click(f'[data-act=prcsq][data-k="{CHEM}"][data-v="1"]')
        await shot(G,'fee3');await G.click('[data-act=prcsok]');await G.wait_for_function("PRC.g.size===1");await idle();t=await G.inner_text('#prcL');check('묶음: 이름·개수 그대로 저장하고 합계','합계 52,000원' in t and '×10' in t,t)
        await G.click('[data-act=prcsed]');await G.fill('#prcSq','흉부');await G.click('[data-act=prcsadd]');await G.click('[data-act=prcsok]');await G.wait_for_function("PRC.g.get('혈액검사').length===3");await idle();t=await G.inner_text('#prcL');check('체중마다 다른 항목이 있으면 체중을 넣어야 합계','체중을 넣으면 합계' in t,t)
        await G.fill('#prcKg','25');t=await G.inner_text('#prcL');check('체중을 넣으면 합계','합계 67,500원' in t,t);await G.fill('#prcKg','20');t=await G.inner_text('#prcL');check('경계면 합계를 안 내요','합계를 못 내요' in t,t);await shot(G,'fee4')
        # 새 엑셀
        n0=open(FF,encoding='utf-8').read();await pick(F2);check('새 엑셀: 다른 것만 보이고 수가표는 저절로 안 바뀌어요',await G.evaluate("[PRC.t,prcN('diff').map(x=>x.p),PRC.v.get("+json.dumps(CBC+'\t')+").p]")==['diff',[25000],22000] and open(FF,encoding='utf-8').read()==n0);await shot(G,'fee5')
        await card(CBC).locator('input').fill('24000');G.dl.clear();await G.click('[data-act=cmx]');check('고치다 닫으면 물어봐요',len(G.dl)==1 and await G.evaluate("!document.querySelector('#xlBox')"))
        await G.evaluate("prcOpen()");await idle();await pick(F2);await card(CBC).locator('[data-act=prcok]').click();await G.wait_for_function("PRC.v.get("+json.dumps(CBC+'\t')+").p===25000");check('확인을 누르면 새 금액으로',True)
        st1=await ST();fb=json.dumps(DB,ensure_ascii=False,default=str);lk=[w for w in ('CBC','흉부','혈액검사','22000','25000') if w in fb or w in st1];check('Firebase·브라우저에 안 남아요',not lk and not [x for x in out if 'CBC' in x[1]+x[2] and not x[1].startswith(U)],(lk,st0[:300],st1[:600]))
        check('서버로 간 글에 이름·번호·날짜가 없어요',not [x for x in out if x[1].startswith(U) and re.search('초코|홍길동|010-|가짜담당|7100|20\\d\\d-',x[2])],[x[2] for x in out if x[1].startswith(U)])
        # 직원 기기(폰)
        V=await op(390,844,STF);await V.evaluate("prcOpen()");await idle(V);t=await V.inner_text('#cmS');check('직원 기기는 보기만','보기만 돼요' in t and CBC in t and await V.locator('[data-act=prcadd],[data-act=prcedit],[data-act=xtpick],#prcL input').count()==0,t[:300])
        check('폰: 옆으로 안 넘쳐요',await V.evaluate("document.querySelector('#cmS').scrollWidth<=document.querySelector('#cmS').clientWidth"));await shot(V,'fee6')
        M=await op(390,844,ADM);await M.evaluate("prcOpen()");await idle(M);await M.set_input_files('#xtF',F1);await idle(M);check('폰: 초안 화면도 안 넘쳐요',await M.evaluate("document.querySelector('#cmS').scrollWidth<=document.querySelector('#cmS').clientWidth"));await M.click('[data-act=prctab][data-v=diff]');await shot(M,'fee7')
        await G.evaluate("PRC.e={};cmClose();localStorage.setItem('sbrecv','http://127.0.0.1:1');prcOpen()");await G.wait_for_function("PRC.no",timeout=12000);check('서버 PC에 안 닿으면 빈 표로 보이지 않고 알려요','수가표 ' not in await G.inner_text('#cmS') and await G.locator('.cmerr').count()==1)
        await b.close()
      lg=''.join(open(os.path.join(r,f),encoding='utf-8',errors='ignore').read() for r,_,fs in os.walk(HD) for f in fs if f.endswith('.log'));check('로그에는 개수만','CBC' not in lg and '22000' not in lg,lg[-300:])
    finally: pr.terminate();shutil.rmtree(HD,ignore_errors=True)
    check('화면 오류 없음',not errs,errs);print('errors',errs);print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
