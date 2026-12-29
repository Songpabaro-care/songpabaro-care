# 📈 만성 관리 새 배치(12/30): 한 표(이름·값·흐름)·값 칸의 세 가지·크게 보기·표·＋오늘 잰 것·📋 차트 글·🧪 추천 검사(근거)·명단 묶기·닫기/뒤로가기·폰
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름 · 자료 읽는 규칙은 chronic_t.py
import asyncio,re,sys,json,datetime,os
os.environ['TZ']='Asia/Seoul'
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
KST=datetime.timezone(datetime.timedelta(hours=9));NOW=datetime.datetime.now(KST).replace(hour=0,minute=30,second=0,microsecond=0)
D=lambda n:(NOW-datetime.timedelta(days=n)).strftime('%Y-%m-%d')
MS=lambda n:int((NOW-datetime.timedelta(days=n)).timestamp()*1000)
J=lambda a:'\n'.join(json.dumps(x,ensure_ascii=False) for x in a)
def I(n,q,dy,tt,rt='PO',u='mg/kg',ea=1): return {'n':n,'u':u,'q':q,'qt':0,'ea':ea,'dy':dy,'tt':tt,'rt':rt}
def R(n,items,days,bw=4): return {'id':f'r{n}','no':'700','t':D(n)+' 11:20','at':MS(n),'sp':'Canine','bw':bw,'days':days,'items':items}
def L(rows): return json.dumps({f'{u}@{MS(n)}':{'t':MS(n),'u':u,'items':{k:str(v) for k,v in it.items()}} for n,u,it in rows})
LAB=lambda n,v,k,name:{'id':f'{name}{n}','k':'lab','f':D(n),'to':'','n':name,'q':str(v),'w':'','at':1}
CKD={'ok':1,'no':'700','rx':J([R(200,[I('Telmisartan 40mg',1,1,60)],60),R(140,[I('Telmisartan 40mg',1,1,60)],60),R(80,[I('Telmisartan 40mg',2,1,60),I('피하수액',0,1,1,'SC','ml',160)],60),R(20,[I('Telmisartan 40mg',2,1,30),I('Amlodipine 5mg',.1,1,30),I('Famotidine 10mg',.5,1,30)],30)]),
 'shot':J([{'id':'e1','n':'다베포이에틴 SC','rt':'SC','t':MS(15)}]),'ck':'{}','man':J([LAB(80,170,'','bp'),LAB(18,160,'','bp'),{'id':'me1','k':'memo','f':D(80),'to':'','n':'','q':'','w':'식욕 좋다고 하심','at':1}]),
 'lab':L([(200,'CHEM',{'CRE-PS':1.8,'BUN-PS':36,'IP-P':4.8,'SDMA':19}),(140,'CHEM',{'CRE-PS':2.2,'BUN-PS':45,'IP-P':5.4}),(80,'CHEM',{'CRE-PS':2.9,'BUN-PS':61,'IP-P':6.6,'SDMA':27}),(20,'CHEM',{'CRE-PS':2.5,'BUN-PS':48,'IP-P':4.7})])}
GI={'ok':1,'no':'701','rx':J([R(20,[I('Prednisolone 5mg',.5,1,30)],30)]),'shot':'','ck':'{}','man':J([{'id':'cc1','k':'cc','f':D(34),'to':'','n':'','q':'6','w':'101111100','at':1}]),'lab':L([(20,'CHEM',{'ALB':1.9})])}
HRT={'ok':1,'no':'703','rx':J([R(100,[I('Furosemide 40mg',1,2,176),I('Pimobendan 5mg',.25,2,176)],88),R(12,[I('Furosemide 40mg',2,2,60),I('Pimobendan 5mg',.25,2,60)],30)]),'shot':'','ck':'{}','man':'','lab':L([(100,'CHEM',{'CRE-PS':1,'K+':4.4}),(12,'CHEM',{'CRE-PS':1.6,'K+':3.6})])}
EMP={'ok':1,'no':'705','rx':'','shot':'','man':'','lab':'{}','ck':'{}'}
RAWS={'700':CKD,'701':GI,'703':HRT,'705':EMP}
CH={'700':('초코','dog','ckd'),'701':('보리','dog','gi'),'703':('두부','dog','hrt'),'704':('까미','cat','ckd'),'705':('새봄','dog','ckd')}
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"00700","species":"dog","category":"외래","logs":[]}},"chronic":{k:{'nm':v[0],'sp':v[1],'dz':v[2],'t':1} for k,v in CH.items()},
      "rechecks":{f"rk-{k}":{"id":f"rk-{k}","name":CH[k][0],"no":"00"+k,"d":D(-n),"why":"재검","src":"카드"} for k,n in(('700',-2),('703',3),('701',40))}}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:700]),flush=True)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');SV={'post':[],'pc':200,'ask':[]}
        async def op(w,h):
            ctx=await b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',has_touch=w<900,is_mobile=w<700,device_scale_factor=2 if OUT else 1,permissions=['clipboard-read','clipboard-write']);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.on('dialog',lambda d:(SV['ask'].append(d.message),asyncio.ensure_future(d.dismiss() if SV.get('no') else d.accept())))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
            async def chr(route):
                r=route.request
                if r.method=='OPTIONS': return await route.fulfill(status=204,headers=H)
                if r.method=='POST': SV['post'].append(json.loads(r.post_data));return await route.fulfill(status=SV['pc'],json={'ok':1},headers=H)
                await route.fulfill(status=200,json=RAWS.get(re.search(r'no=(\d+)',r.url).group(1),EMP),headers=H)
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/.*'),chr)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length&&ST.chronic&&ST.chronic.v&&ST.rechecks&&ST.rechecks.v",timeout=20000);return pg
        async def opn(pg,no): await pg.evaluate("no=>{CM.dirty=CM.ind=false;if(CM.no)cmClose();cmOpen(no)}",no);await pg.wait_for_function("CM.D&&CM.ax")
        CELL="k=>document.querySelectorAll('#cmC .czr')[CM.rows.findIndex(r=>r.k===k)].children[1].innerText.replace(/\\s+/g,' ')"
        # ① 노트북(1366×768 화면에서 크롬 안쪽 707): 약과 첫 수치들이 스크롤 없이 함께 보이고, 값과 그래프가 같은 줄
        pg=await op(1366,707);ev=pg.evaluate;await opn(pg,'700');OUT and await pg.screenshot(path=OUT+'/lap.png')
        o=await ev("(()=>{const r=q=>document.querySelector(q).getBoundingClientRect(),B=r('#cmB'),row=[...document.querySelectorAll('#cmC .czr.lab')].map(e=>{const v=e.children[1].getBoundingClientRect(),s=e.children[2].getBoundingClientRect();return Math.abs(v.top+v.height/2-s.top-s.height/2)});return {crea:r('#cmM_crea').bottom,po:document.querySelector('#cmC .czr.po').getBoundingClientRect().top,B:[B.top,B.bottom],mx:Math.max(...row),n:row.length}})()")
        check('약 줄과 크레아티닌이 첫 화면에 함께 보여요',o['po']>=o['B'][0] and o['crea']<=o['B'][1],o);check('값 칸과 그래프가 같은 줄',o['n']>=4 and o['mx']<2,o)
        h=await ev("document.querySelector('#cmH').innerText.replace(/\\s+/g,' ')");check('머리에 마지막 검사·재검 지남·약 끝나는 날','마지막 검사' in h and '20일 전' in h and '2일 지남' in h and '9일 남음' in h,h)
        c=await ev(CELL,'M:crea');check('값 칸: 최근 값·표시·지난번과 차이',c.startswith('2.5▲') and '지난번 2.9 (-0.4)' in c,c)
        c=await ev(CELL,'M:sdma');check('다른 날보다 오래된 값에는 잰 날이 붙어요',c.startswith('27▲') and await ev("d=>cmMy(d)",D(80)) in c,c);c=await ev(CELL,'R:텔미사르탄');check('약 줄: 지금 용량과 언제까지','2 mg/kg/일' in c and '까지' in c,c)
        # ② 날짜 고르기
        X=lambda i:ev("i=>CM.ax.x([...CM.ax.lab].sort()[i])",i);bx=await pg.locator('#cmM_crea').bounding_box();x=await X(1);await pg.mouse.move(bx['x']+x,bx['y']+20);await pg.wait_for_timeout(60);check('마우스를 올리면 그날 값',(await ev(CELL,'M:crea')).startswith('2.2▲') and await ev("CM.md.k")=='now',await ev(CELL,'M:crea'))
        await pg.mouse.click(bx['x']+x,bx['y']+20);await pg.mouse.move(700,8);await pg.wait_for_timeout(60);check('누르면 그날로 고정 · 그날 없는 수치는 앞의 값과 날짜를 함께',(await ev(CELL,'M:crea')).startswith('2.2▲') and '그날 없음' in await ev(CELL,'M:sdma') and '19' in await ev(CELL,'M:sdma'),await ev(CELL,'M:sdma'))
        await pg.keyboard.press('ArrowRight');check('→ 키로 다음 검사 날',await ev("CM.md.d")==D(80),await ev("CM.md.d"));await pg.click('#cmNav [data-act=cmnow]');check('최근 값으로',await ev("CM.md.k")=='now')
        await pg.click('#cmAxT .czc >> nth=0');c=await ev(CELL,'M:crea');s=await ev("document.querySelector('#cmSay').innerText");check('번호를 누르면 약 바뀌기 전 → 뒤',c.startswith('2.9 → 2.5▲') and '60일 뒤' in c and '텔미사르탄' in s and '수의사가 판단' in s,[c,s]);c=await ev(CELL,'R:텔미사르탄');check('약 줄에는 무엇이 바뀌었는지','1 → 2' in c,c);await pg.click('#cmAxT .czc >> nth=0');check('다시 누르면 풀려요',await ev("CM.md.k")=='now')
        await ev("(i=>{CM.md={k:'chg',i};cmShow()})(CM.D.C[CM.D.C.length-1].i)");c=await ev(CELL,'J:다베포이에틴');s=await ev(CELL,'M:bp');h=await ev(CELL,'J:피하수액');check('바뀐 지 30일이 안 됐으면 지난 날만큼만 세고, 0회 대신 없음','없음 → 1회' in c and '앞 30일 · 뒤 21일' in c and '기록 없음' in h and '0회' not in c+h,[c,h]);check('앞 값을 바뀌기 며칠 전에 쟀는지도',s.startswith('170 → 160') and '60일 전 → 2일 뒤' in s,s);await ev("CM.md={k:'day',d:'%s'};cmShow()"%D(15));c=await ev(CELL,'J:다베포이에틴');check('주사 줄: 이름을 두 번 안 적어요',c=='1회 SC 케어 앱',c);await ev("CM.md={k:'now'};cmShow()")
        await pg.click('#cmC .czn[data-k="M:phos"]');check('이름을 누르면 크게(값 목록까지)',await ev("[document.querySelectorAll('.czbg span').length,document.querySelector('#cmC .czn[data-k=\"M:phos\"]').getAttribute('aria-expanded'),document.querySelector('#cmM_phos').getBoundingClientRect().height>150]")==[4,'true',True]);await pg.click('#cmC .czn[data-k="M:phos"]')
        n=await ev("CM.rows.length");await pg.click('#cmC [data-act=cmoth]');check('다른 약 보기',await ev("CM.rows.some(r=>r.n==='파모티딘')") and await ev("CM.rows.length")==n+1);await pg.click('#cmC [data-act=cmoth]')
        # ③ 표
        await pg.click('#cmH [data-act=cmvw][data-k=d]');t=await ev("[...document.querySelectorAll('.cztw tr')].map(r=>[...r.children].map(c=>c.innerText.replace(/\\s+/g,' ')))");check('날짜별 표: 오른쪽 끝이 최근 · 수치 먼저',t[0][-1].startswith(await ev("d=>cmYd(d)",D(18))) and t[1][0].startswith('크레아티닌') and t[1][-2:]==['2.5▲','·'] and t[-1][0]=='메모',t[:2]+t[-1:])
        await pg.click('#cmH [data-act=cmvw][data-k=m]');t=await ev("document.querySelector('.cztw').innerText");check('달별 표: 수액은 그 달 합계','160cc' in t and '1회' in t,t);await pg.click('#cmH [data-act=cmvw][data-k=g]')
        # ④ ＋ 오늘 잰 것
        P=SV['post'];await pg.click('#cmH [data-act=cmdw][data-k=in]');check('열면 첫 칸에 커서 · 질환에 맞는 칸(혈압·체중)',await ev("[document.activeElement.dataset.ci,...[...document.querySelectorAll('#cmPin input[inputmode]')].map(e=>e.dataset.ci)]")==['bp','bp','wt'])
        gw=await ev("[document.querySelector('#cmB').getBoundingClientRect().right<=document.querySelector('#cmDw').getBoundingClientRect().left+1,document.querySelector('#cmB').scrollWidth-document.querySelector('#cmB').clientWidth]");check('PC에서는 옆 칸을 열어도 그래프가 안 가려져요',gw==[True,0],gw)
        await pg.fill('#cmPin [data-ci=bp]','1600');await pg.click('#cmPin [data-act=cminsave]');check('지난번과 많이 다르면 한 번 더 물어봐요',P==[] and '많이 달라요' in await ev("document.querySelector('#cmInM').innerText"),P)
        await pg.fill('#cmPin [data-ci=bp]','');await pg.fill('#cmPin [data-ci=wt]','39');await pg.click('#cmPin [data-act=cminsave]');check('처방전 체중만 있어도 열 배로 적은 것을 잡아요',P==[] and '체중 39' in await ev("document.querySelector('#cmInM').innerText"),[P,await ev("document.querySelector('#cmInM').innerText")])
        await pg.fill('#cmPin [data-ci=bp]','150');await pg.fill('#cmPin [data-ci=wt]','3,9');await pg.fill('#cmPin [data-ci=memo]','물을 많이 마신대요');await ev("applyEv(ST.chronic,{path:'/700/t',data:1},false);softRender();render()");await pg.wait_for_timeout(300);await pg.click('#cmPin [data-act=cminsave]');await pg.wait_for_timeout(350)
        check('여러 가지를 한 번에 저장(쉼표는 점으로)',[(x['k'],x['n'],x['q'],x['w'],x['f']) for x in P]==[('lab','bp','150','',D(0)),('lab','wt','3.9','',D(0)),('memo','','','물을 많이 마신대요',D(0))],P);c=await ev(CELL,'M:bp');check('저장하면 바로 값 칸에',c.startswith('150') and '지난번 160' in c,c)
        await pg.click('#cmPin [data-act=cminsave]');await pg.wait_for_timeout(80);check('같은 값은 두 번 안 보내요',len(P)==3,P);await pg.fill('#cmPin [data-ci=bp]','152');await pg.click('#cmPin [data-act=cminsave]');await pg.wait_for_timeout(250);check('같은 날 고치면 같은 id로',len(P)==4 and P[3]['id']==P[0]['id'] and P[3]['q']=='152',P[-1])
        await pg.fill('#cmPin [data-ci=memo]','');await pg.click('#cmPin [data-act=cminsave]');check('메모를 비우면 지우는 곳을 알려 줘요(저절로 안 지워요)',len(P)==4 and '[고치기]에서' in await ev("document.querySelector('#cmInM').innerText"));await pg.fill('#cmPin [data-ci=memo]','물을 많이 마신대요')
        SV['pc']=500;await pg.fill('#cmPin [data-ci=wt]','4');await pg.click('#cmPin [data-act=cminsave]');await pg.wait_for_timeout(250);check('저장이 안 되면 적은 것이 남아요',await pg.input_value('#cmPin [data-ci=wt]')=='4' and '저장하지 못한' in await ev("document.querySelector('#cmInM').innerText"),await ev("document.querySelector('#cmInM').innerText"));SV['pc']=200
        # ⑤ 닫기: ESC는 옆 칸부터 · 적던 것이 있으면 물어봐요
        await pg.keyboard.press('Escape');check('ESC는 옆 칸만 닫아요',await ev("CM.dw+CM.no")=='700');SV['no']=1;await pg.keyboard.press('Escape');await pg.wait_for_timeout(80);check('적던 것이 있으면 물어보고, 아니요면 그대로',await ev("CM.no")=='700' and '적던 기록' in SV['ask'][-1],SV['ask']);SV['no']=0;await pg.keyboard.press('Escape');await pg.wait_for_timeout(80);check('네를 누르면 닫혀요',await ev("CM.no")=='')
        # ⑥ 추천 검사: 규칙마다 근거가 있어요
        bad=await ev("CMRL.filter(r=>!(r.w&&r.q&&[r.s,r.sc].filter(Boolean).every(s=>CMSR[s]&&/^https:\\/\\//.test(CMSR[s][1]))&&r.t.split(',').every(k=>CMTS[k])&&(r.rx||'').split(',').filter(Boolean).every(k=>CMRX[k])&&(r.nx||'').split(',').filter(Boolean).every(k=>CMRX[k])&&(r.dz||'').split(',').filter(Boolean).every(k=>CMD[k])&&[r.every,r.after,r.ph,r.vis,r.no].filter(Boolean).length===1&&[r.every,r.after,...(r.ph||[]).slice(1)].filter(Boolean).every(a=>a[1]==null||a[0]<=a[1])&&(r.dz||r.rx||r.ep))).map(r=>r.t+r.w)");check('규칙마다 우리말·원문·출처 링크가 있고 간격이 거꾸로가 아니에요',bad==[] and await ev("CMRL.length")>=45,bad)
        REC="([r,dz,cat,at])=>{CM.no='z';ST.chronic.v.z={nm:'z',sp:cat?'cat':'dog',dz};CM.raw=r;const D=CM.D=cmBuild(r,cat,dz.split(',')),o=Object.fromEntries(cmRec(D,at).map(x=>[x.k,[x.st,x.L.map(l=>l.say).join(' / '),x.L[0].s[0],x.last]]));CM.no='';delete ST.chronic.v.z;CM.raw=CM.D=null;return o}"
        rec=lambda r,dz,cat=False,at='':ev(REC,[r,dz,cat,at]);MOD=lambda r,**k:{**r,**k}
        TEL=J([R(80,[I('Telmisartan 40mg',1,1,60)],60),R(20,[I('Telmisartan 40mg',2,1,30)],30)]);a=await rec(MOD(CKD,rx=TEL),'ckd');check('약을 바꾼 날 뽑은 피는 바꾼 뒤 검사로 안 세요 → 할 때가 됐어요',a['kid'][0]==0 and '바뀜, 20일째' in a['kid'][1] and 'IRIS 사구체병' in a['kid'][2],a);check('한 적 없는 검사는 기록이 없다고만',a['upc'][0]==2 and a['upc'][3]=='' and a['fe'][0]==2,a)
        a=await rec(MOD(CKD,rx=TEL,lab=L([(80,'CHEM',{'CRE-PS':2.9}),(12,'CHEM',{'CRE-PS':2.5,'K+':4.5,'UPC':.4})])),'ckd');check('바꾼 뒤에 했으면 넘어가고, 다음 때를 알려 줘요 · 기계 이름 UPC도 찾아요',a['kid'][0]==3 and '8일 뒤에 했어요' in a['kid'][1] and a['upc'][3]==D(12),a)
        N=['포르테코 5mg','소론도정','사이폴엔 연질캡슐','이뮤란 50mg','세민트라 4mg/ml','UpCard 3mg','셀셉트','Toremifene 60mg'];o=await ev("N=>N.map(cmName)",N);check('상품명으로 적힌 약도 성분 이름으로 이어져요 · 비슷한 글자의 다른 약은 그대로',o==['베나제프릴','프레드니솔론','사이클로스포린','아자티오프린','텔미사르탄','토르세미드','미코페놀레이트','Toremifene'],o)
        o,a=[await rec(MOD(CKD,rx=J([R(80,[I(n,1,1,60)],60),R(20,[I(n,2,1,30)],30)])),'ckd') for n in('Benazepril 5mg','포르테코 5mg')];check('상품명이어도 추천 검사가 똑같아요',o==a and 'kid' in a and a['kid'][0]==0,[o,a])
        a=await rec(CKD,'ckd',True);check('고양이는 고양이 지침으로','고양이' in a['kid'][2] and all('강아지' not in v[2] for v in a.values()),a)
        a=await rec(HRT,'hrt');check('이뇨제를 올린 뒤 신장 수치·전해질을 안 봤으면 할 때 · 심부전 약을 먹으면 B1기 초음파 규칙은 빼요',a['kid'][0]==0 and a['ion'][0]==0 and 'ech' not in a and a['srr'][0]in(2,4),a)
        g=await rec(GI,'gi');check('PLE: 알부민이 낮으면 1~2주, 정상이면 2~3달',g['alb'][0]==0 and (await rec(MOD(GI,lab=L([(20,'CHEM',{'ALB':3})])),'gi'))['alb'][0]==3,g);g=await rec(MOD(GI,rx=J([R(50,[I('Prednisolone 5mg',1,1,30)],30),R(20,[I('Prednisolone 5mg',.5,1,30)],30)])),'gi');check('약을 맞추는 중이고 장염 점수가 34일 전이면 할 때',g['cc'][0]==0,g)
        g=await rec(MOD(GI,rx=J([R(n,[I('Prednisolone 5mg',.5,1,30)],30) for n in(95,65,35,5)])),'gi');check('약이 60일 넘게 그대로면 "치료를 맞추는 동안"의 간격으로 재촉하지 않아요',g['cc'][0]==1,g)
        a=await rec(MOD(CKD,shot='',rx=J([R(20,[I('Prednisolone 5mg',1,1,30)],30)])),'thy');check('해당 규칙이 없으면 아무것도 안 지어내요',a=={},a);f=await rec(MOD(HRT,rx=J([R(12,[I('Pimobendan 5mg',.25,2,60)],30)])),'hrt',at=D(-400));check('재검 날 기준으로도 견줘요(심장)',set(f)>={'srr','wt'},f)
        TR=MOD(CKD,shot='',man='',lab='{}',rx=J([R(60,[I('Trilostane 10mg',1,1,30)],30),R(20,[I('Trilostane 10mg',1,1,30)],30)]));a=await rec(TR,'cus');f=await rec(TR,'cus',True);check('쿠싱 약: 강아지는 ACTH·전해질, 고양이는 고양이 절의 검사만','act' in a and 'ion' in a and 'cbc' not in a and 'cbc' in f and 'act' not in f and 'ion' not in f,[a,f])
        # ⑦ 추천 검사 화면 · 차트 글
        await opn(pg,'703');check('단추에 지금 할 검사 수',(await ev("document.querySelector('#cmH .czrc b').textContent"))=='2');await pg.click('#cmH .czrc');t=await ev("document.querySelector('#cmPrec').innerText");check('초안 표시·근거·재검 날 기준',all(w in t for w in('초안 · 원장님 확인 전','할 때가 됐어요','근거 · ','할지는 수의사가 정해요','오늘 기준','기준')),t);OUT and await pg.screenshot(path=OUT+'/rec.png')
        await ev("document.querySelectorAll('#cmPrec details').forEach(d=>d.open=true)");q=await ev("[...document.querySelectorAll('#cmPrec .czqr')].map(e=>[e.querySelector('q').innerText.length>10,e.querySelector('a').href.startsWith('https://'),e.querySelector('a').rel])");check('펴면 원문 문장과 링크',len(q)>5 and all(x==[True,True,'noopener'] for x in q),q)
        await pg.click('#cmPrec [data-act=cmrat][data-k="1"]');check('재검 날 기준으로 바꾸기',await ev("CM.rat")=='1');await pg.click('#cmPrec [data-act=cmrco][data-k=kid]');check('고르면 표시',await ev("document.querySelector('#cmPrec [data-act=cmrco][data-k=kid]').getAttribute('aria-checked')")=='true');await pg.click('#cmDw [data-act=cmdw][data-k=tx]')
        t=await pg.input_value('#cmTx');check('차트 글: 있는 사실과 고른 검사만',all(w in t for w in('[만성 관리]','푸로세미드','크레아티닌 1.6▲','약 바뀜','재검','다음에 할 검사: 크레아티닌 · BUN')) and not re.search('효과가|악화|호전|부작용|때문에',t),t)
        await pg.fill('#cmTx',t+'\n직접 적음');await pg.click('#cmPtx [data-act=cmcopy]');await pg.wait_for_timeout(150);check('고친 글 그대로 복사',(await ev("navigator.clipboard.readText()")).endswith('직접 적음'));await ev("cmRe()");check('새로 그려도 고친 글은 그대로',(await pg.input_value('#cmTx')).endswith('직접 적음'));await pg.click('#cmPtx [data-act=cmtxr]');check('처음 글로',await pg.input_value('#cmTx')==t)
        # ⑧ 기록이 없는 아이 · 질환 바꾸기
        await ev("cmClose();cmOpen('705')");await pg.wait_for_selector('.czem');t=await ev("document.querySelector('#cmS').innerText");check('기록이 없으면 넣는 곳을 알려 줘요','아직 쌓인 기록이 없어요' in t and '예전 기록 넣기' in t and '기록 없음' in t,t);await pg.click('.czem [data-k=ed]');check('거기서 바로 고치기 칸으로',await ev("CM.dw")=='ed')
        await pg.click('#cmH [data-act=cmdzo]');await pg.click('#cmH [data-act=cmdz][data-k=thy]');await pg.wait_for_timeout(150);check('질환 더하기 · 고르는 줄은 열린 채',await ev("[cmDzs().sort().join(),CM.dzo]")==['ckd,thy',True] and DB['rooms']['songpa-baro-care']['chronic']['705']['dz'].count(',')==1);await ev("CM.dirty=false;cmClose()")
        await opn(pg,'701');await ev("CM.raw.lab=JSON.stringify({'CHEM@1':{t:Date.now()-3*864e5,u:'CHEM',items:{CRP:'0'}}});cmDraw()");o=await ev("[/NaN|Infinity/.test(document.querySelector('#cmC').innerHTML),document.querySelectorAll('#cmM_crp circle.cmpt2').length]");check('값이 0 하나뿐인 검사도 그래프가 그려져요',o==[False,1],o);await ev("cmClose()")
        # ⑨ 명단: 먼저 볼 아이부터 · 찾기 · 질환으로 고르기
        await ev("S.room='ord';S.sel.ord=null;S.ordF='cm';render()");G="[...document.querySelectorAll('#list .cmlg')].map(e=>[e.querySelector('h4').childNodes[0].textContent.trim(),...[...e.querySelectorAll('.cmli b')].map(x=>x.textContent.trim().slice(-2))])";t=await ev(G);check('명단: 재검 지남 → 7일 안 → 그 밖',t==[['재검 날이 지났어요','초코'],['7일 안에 재검이에요','두부'],['그 밖','보리','까미','새봄']],t)
        o=await ev("[...document.querySelectorAll('#list .cmlg')].map(e=>getComputedStyle(e).display)");check('명단 묶음이 다른 규칙에 안 깨져요',set(o)=={'block'},o);await pg.fill('#cmLQ','두');check('이름으로 찾기',await ev("[...document.querySelectorAll('#list .cmli')].length")==1);await pg.fill('#cmLQ','704');check('번호로 찾기','까미' in await ev("document.querySelector('#cmLB').innerText"));await ev("render()");check('다시 그려져도 찾던 글자는 그대로',await pg.input_value('#cmLQ')=='704');await pg.fill('#cmLQ','')
        await pg.click('#list [data-act=cmlf][data-k=ckd]');check('질환으로 고르기',await ev("[...document.querySelectorAll('#list .cmli')].length")==3);await pg.click('#list [data-act=cmlf][data-k=""]');await pg.context.close()
        # ⑩ 폰·아이패드
        pg=await op(390,844);ev=pg.evaluate;await ev("history.pushState({},'')");await opn(pg,'700');OUT and await pg.screenshot(path=OUT+'/ph.png');o=await ev("[document.querySelector('#cmM_crea').getBoundingClientRect().top<document.querySelector('#cmC .czr.po').getBoundingClientRect().top,getComputedStyle(document.querySelector('#cmFt')).display,document.querySelector('#cmFt').getBoundingClientRect().bottom<=innerHeight+1]");check('폰: 수치가 약보다 위 · 단추는 아래에',o==[True,'grid',True],o)
        bx=await pg.locator('#cmM_crea').bounding_box();await pg.touchscreen.tap(bx['x']+await ev("CM.ax.x([...CM.ax.lab].sort()[1])"),bx['y']+30);await pg.wait_for_timeout(120);check('폰: 누르면 그날 값과 날짜 띠',await ev("CM.md.d")==D(140) and await ev("getComputedStyle(document.querySelector('.czsy')).display")=='flex',await ev("JSON.stringify(CM.md)"))
        o=await ev("(()=>{const H=()=>[...document.querySelectorAll('#cmC .czr')].map(e=>e.offsetHeight),cut=()=>[...document.querySelectorAll('#cmC .czv')].some(e=>e.scrollWidth>e.clientWidth+1);CM.md={k:'now'};cmShow();const a=H(),bad=[];[...CM.D.C.map(c=>({k:'chg',i:c.i})),...[...CM.ax.lab].map(d=>({k:'day',d}))].forEach(m=>{CM.md=m;cmShow();if(H().some((h,i)=>h>a[i]+1)||cut())bad.push(JSON.stringify(m)+H())});CM.md={k:'now'};cmShow();return bad})()");check('폰: 날짜·번호를 눌러도 줄 높이가 안 튀고 글자가 안 잘려요',o==[],o)
        for k in('in','rec','tx','ed'): await ev("k=>cmDwSet(k,1)",k);o=await ev("(e=>[e.scrollWidth-e.clientWidth,document.querySelector('#cmDw').getBoundingClientRect().width])(document.querySelector('#cmDw .czdb'))");check(f'폰 옆 칸({k}): 전체 화면 · 옆으로 안 넘쳐요',o==[0,390],o)
        await pg.go_back();await pg.wait_for_timeout(150);check('폰 뒤로가기는 옆 칸부터',await ev("CM.dw+CM.no")=='700');await pg.go_back();await pg.wait_for_timeout(150);check('한 번 더 누르면 창이 닫혀요',await ev("CM.no")=='')
        for k in('d','m'): await opn(pg,'700');await ev("k=>{CM.vw=k;cmGrid()}",k);o=await ev("(e=>e.scrollWidth-e.clientWidth)(document.querySelector('#cmB'))");check(f'폰 표({k})는 표만 옆으로 움직여요',o<=0,o)
        await pg.context.close();pg=await op(820,1180);await opn(pg,'700');o=await pg.evaluate("(e=>[e.scrollWidth-e.clientWidth,e.scrollHeight-e.clientHeight<=140])(document.querySelector('#cmB'))");check('아이패드 세로: 한 화면쯤에 다 들어와요',o==[0,True],o)
        await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAIL');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
