# 📈 만성 관리 화면: 서버 PC가 준 처방·주사·혈액·검진 글자를 화면용 자료로 바꾸는 규칙과, 목록·창·직접 넣기·고치기·빼기, 못 받을 때 안내
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,json,datetime,os
os.environ['TZ']='Asia/Seoul'
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
OUT=sys.argv[1] if len(sys.argv)>1 else ''
KST=datetime.timezone(datetime.timedelta(hours=9));NOW=datetime.datetime.now(KST).replace(hour=0,minute=30,second=0,microsecond=0)   # 새벽 0시 30분: 세계 표준시로는 전날
D=lambda n:(NOW-datetime.timedelta(days=n)).strftime('%Y-%m-%d')
MS=lambda n:int((NOW-datetime.timedelta(days=n)).timestamp()*1000)
J=lambda a:'\n'.join(x if isinstance(x,str) else json.dumps(x,ensure_ascii=False) for x in a)
def I(n,q,ea,dy,tt,rt='PO',u='mg/kg',**k): return dict({'n':n,'u':u,'q':q,'qt':0,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,n,items,days=0,bw=4.2,at=0): return {'id':id,'no':'00700','t':D(n)+' 18:20','at':MS(n)+at,'sp':'Canine','bw':bw,'days':days,'items':items}
FL=lambda cc:I('피하수액',0,cc,1,1,'SC',u='ml')
RAW={'ok':1,'no':'700',
 'rx':J([R('a1',200,[I('Telmisartan 40mg',1,1,1,30),I('레날 어드밴스드',0,30,1,30,u='EA'),FL(160)],30),
  R('a2',160,[I('Telmisartan 40mg',2,1,1,30),FL(1)],30),
  R('b1',60,[I('Telmisartan 40mg',1.5,1,1,30),FL(150)],30,at=1),R('b2',60,[I('Telmisartan 40mg',2,1,1,30),FL(160)],30,at=2),   # 같은 날 다시 뽑음
  '{깨진 줄',{'done':'b2','at':1},
  R('c1',10,[I('Prednisolone 5mg',1,1,1,7,u='mg/kg eod'),I('추가조제',1,1,1,1,'',u=''),FL(160)],14),R('c1',10,[FL(160)],14),
  R('d1',100,[I('Cyclosporine 50mg',5,1,1,7),I('Cyclosporine 50mg',2.5,1,1,7),I('Famotidine 10mg','','','','',raw='mg/kg 1/2 - - 2'),I('Cefazolin mg/kg 1 18 3.6 1 3 PO Maropitant 16mg',1,1,1,1)],14)]),
 'shot':J([{'id':'s1','n':'피하수액 160','rt':'SC','t':MS(10)},{'id':'s2','n':'다베포이에틴 SC','rt':'SC','t':MS(40)},{'id':'s3','n':'다베포이에틴 SC','rt':'SC','t':MS(33)},{'id':'s3','undo':1},{'id':'s4','n':'피하수액 100ml','rt':'SC','t':MS(60)}]),
 'man':J([{'id':'m1','k':'bp','f':'x'},{'id':'m2xx','k':'home','f':D(90),'to':'','n':'2','q':'100','w':'','at':1},{'id':'m3xx','k':'lab','f':D(5),'to':'','n':'bp','q':'172','w':'','at':1},{'id':'m4xx','k':'lab','f':D(4),'to':'','n':'crea','q':'9','w':'','at':1},{'id':'m4xx','del':1,'at':2}]),
 'lab':json.dumps({**{f'CHEM@{MS(n)}':{'t':MS(n),'u':'CHEM','items':{'CRE-PS':str(c),'BUN-PS':str(b),'IP-P':'5.1'}} for n,c,b in((200,2.4,48),(150,2.9,61),(60,3.1,70),(10,2.7,55))},**{f'CBC@{MS(n)}':{'t':MS(n),'u':'CBC','items':{'HCT':str(h)}} for n,h in((200,31),(60,24),(10,29))},f'URINE@{MS(10)}':{'t':MS(10),'u':'URINE','items':{'GLU':'999','CRE':'99'}}}),
 'ck':json.dumps({D(60):{'crea':3.0,'bp':150,'wt':4.1,'e_laao':1.7,'ccecai':5,'ccn':7}})}
GI={'ok':1,'no':'701','shot':J([{'id':'w1','n':'세레니아 SC','rt':'SC','t':MS(90),'bw':10},{'id':'w2','n':'세레니아 SC','rt':'SC','t':MS(3),'bw':9.5}]),'rx':J([R('g1',2,[I('Prednisolone 5mg',1,1,2,14)],7,bw=12)]),'lab':json.dumps({f'CHEM@{MS(5)}':{'t':MS(5),'u':'CHEM','items':{'ALB':'1.95'}}}),
 'man':J([{'id':'cc01','k':'cc','f':D(60),'to':'','n':'','q':'12','w':'222211110','at':1},{'id':'cc02','k':'cc','f':D(40),'to':'','n':'','q':'4','w':'11-2-----','at':1}]),'ck':'{}'}
EN={'ok':1,'no':'702','rx':J([R('e1',30,[I('Trilostane 30mg',2,1,2,60),I('Levothyroxine 0.1mg',20,1,2,60,u='mcg/kg'),I('Methimazole 5mg',2.5,1,2,60,u='mg/cat')],30)]),'man':'','shot':'','ck':json.dumps({D(9):{'hr':120,'sg':1.035}}),
 'lab':json.dumps({f'H@{MS(9)}':{'t':MS(9),'u':'H','items':{'CORT':'2.1','T4':'0.9','fT4':'0.8','cTSH':'0.7','Na+':'145','K+':'5.4'}},f'H@{MS(9)+3600000}':{'t':MS(9)+3600000,'u':'H','items':{'Cortisol':'8.4'}},f'H@{MS(30)}':{'t':MS(30),'u':'H','items':{'CORT':'<1.0'}}})}
BODY="document.querySelector('#cmS').innerText"
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"00700","species":"dog","category":"외래","logs":[]}},"rechecks":{"rk-1":{"id":"rk-1","name":"초코","no":"00700","d":D(2),"why":"재검","src":"카드"}}}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:700]),flush=True)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        SV={'code':200,'post':[],'pc':200}
        async def op(w,h,dark=False):
            ctx=await b.new_context(viewport={'width':w,'height':h},timezone_id='Asia/Seoul',has_touch=w<761,device_scale_factor=2 if OUT else 1);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2);H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
            async def chr(route):
                r=route.request
                if r.method=='OPTIONS': return await route.fulfill(status=204,headers=H)
                if SV['code']==0: return await route.abort()
                if r.method=='POST': SV['post'].append(json.loads(r.post_data));return await route.fulfill(status=SV['pc'],json={'ok':1},headers=H)
                await route.fulfill(status=SV['code'],json=GI if 'no=701' in r.url else EN if 'no=702' in r.url else RAW,headers=H)
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/.*'),chr)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000)
            if dark: await pg.evaluate("document.documentElement.dataset.theme='dark'")
            return pg
        pg=await op(1280,900)
        # ① 자료 바꾸기 규칙
        B=await pg.evaluate("r=>{const b=cmBuild(r,false,['ckd']);b.hid=[...b.hid];return b}",RAW);tel=next(x for x in B['R'] if x['n']=='텔미사르탄')['s'];fl={e['d']:e for x in B['J'] if x['n']=='피하수액' for e in x['ev']};M={k:{x['d']:x for x in v} for k,v in B['M'].items()}
        check('먹는 약 막대는 처방 일수에서 끝나요(그 뒤는 기록 없음)',tel[0]['d']==D(200) and tel[0]['e']==D(170) and tel[0]['v']==1,tel)
        check('같은 날 다시 뽑은 처방전은 마지막 것만',len(tel)==3 and tel[2]['v']==2,tel)
        check('개수 칸 160 = 160cc',fl[D(200)]['cc']==160 and fl[D(200)]['c']==1,fl)
        check('개수 칸이 1이면 양 모름 · 1회',fl[D(160)]['cc'] is None and fl[D(160)]['c']==1 and '양 모름' in fl[D(160)]['tx'],fl)
        check('같은 날 처방전 + 케어 앱은 1회로',fl[D(10)]['c']==1 and fl[D(10)]['cc']==160 and fl[D(10)]['df']=='' and '처방전' in fl[D(10)]['src'] and '케어 앱' in fl[D(10)]['src'],fl[D(10)])
        check('양이 서로 다르면 둘 다 알려 줘요',fl[D(60)]['c']==1 and '160' in fl[D(60)]['df'] and '100' in fl[D(60)]['df'],fl[D(60)])
        dar=next(x for x in B['J'] if x['n']=='다베포이에틴')['ev'];check('취소한 주사는 빼고, 새벽 0시 30분 기록은 우리나라 날짜로',[e['d'] for e in dar]==[D(40)],dar)
        eod=next(x for x in B['R'] if x['n']=='프레드니솔론')['s'][0];check('이틀에 한 번은 하루 용량을 계산하지 않고 글자로',eod['v'] is None and eod['lb']=='1 EOD' and eod['dx']=='1 mg/kg EOD' and eod['days']==14,eod)
        check('혈액: 기계 이름이 달라도 같은 수치 · 소변은 안 섞임 · 검진보다 장비 값',M['crea'][D(60)]['v']==3.1 and M['crea'][D(10)]['v']==2.7 and M['phos'][D(10)]['v']==5.1,M['crea'])
        check('혈압은 검진과 손으로 넣은 것이 함께 · 지운 기록은 안 나옴',M['bp'][D(60)]['v']==150 and M['bp'][D(5)]['v']==172 and D(4) not in M['crea'],M['bp'])
        two=next(x for x in B['R'] if x['n']=='사이클로스포린')['s'][0];check('한 처방전에 같은 약 두 줄(줄여 가는 처방)이면 둘 다 보여요',two['v'] is None and '5 mg/kg SID 7일치 + 2.5 mg/kg SID 7일치'==two['lb'] and two['days']==14,two)
        fam=next(x for x in B['R'] if x['n']=='파모티딘')['s'][0];check('용량을 못 읽은 줄도 숨기지 않아요',fam['lb']=='용량 못 읽음' and B['X']==[D(100)],[fam,B['X']])
        check('질환을 고르기 전(그 밖)에는 먹는 약이 다 보여요',await pg.evaluate("r=>cmBuild(r,false,['etc']).R.every(x=>x.on)",RAW))
        check('추가조제는 약으로 안 셈',not any('추가' in x['n'] for x in B['R']+B['J']),[x['n'] for x in B['R']])
        u=await pg.evaluate("[cmPoD(.5,2),cmPoD(1,1),cmPoD(3,0),cmPoD(2,6).dx,cmArw(cmPoD(1,2),cmPoD(2,2),'→'),cmArw(cmPoD(1,1),cmPoD(.5,2),'→'),cmTx({k:'drug',n:'가',q:'1',w:'2'})(),cmTx({k:'drug',n:'가',q:'3',w:''})()]")
        check('용량은 한 번 용량 + 횟수 (막대 높이만 하루 총량) · 횟수를 안 적은 예전 손 기록은 "하루"로 그대로',u[0]=={'v':1,'u':'mg/kg','lb':'0.5 BID','dx':'0.5 mg/kg BID'} and u[1]['dx']=='1 mg/kg SID' and u[2]['dx']=='하루 3 mg/kg' and u[2]['v']==3 and u[3]=='2 mg/kg 하루 6회' and u[4]=='1→2 BID' and u[5]=='1 SID→0.5 BID' and '가 1 mg/kg BID' in u[6] and '가 하루 3 mg/kg' in u[7],u)
        nm=await pg.evaluate("['(02) 피하수액 (SC)','SC 수액','다베 1','Darbepoetin inj','네스프','에포카인','에리스로포이에틴 SC','어리스로포이에틴','Erythropoietin inj','EPO','에리스로마이신','Telmisartan 80mg','레날 어드밴스드 40g'].map(cmName)");check('이름이 조금 달라도 한 줄로',nm==['피하수액','피하수액','다베포이에틴','다베포이에틴','다베포이에틴',*['에리스로포이에틴']*5,'에리스로마이신','텔미사르탄','레날 어드밴스드'],nm)
        en=await pg.evaluate("['Darbepoetin alfa inj 25mcg','Darbepoietin','Darbopoetin SC','Aranesp','Erythropoetin 4000IU/ml','Epoetin alfa','Epokine','Erythromycin'].map(n=>[cmName(n),cmIsEp(n)])");check('영어 이름·철자 차이·제품명도 두 약으로 모여요',en==[['다베포이에틴',True]]*4+[['에리스로포이에틴',True]]*3+[en[7]] and en[7][1] is False,en)
        ep=await pg.evaluate("[{n:'다베포이에틴',u:'mcg/kg',q:1,ea:1},{n:'Darbepoetin',u:'mcg/kg',q:0,ea:1},{n:'에리스로포이에틴',u:'ml',q:0,ea:.2},{n:'에리스로포이에틴 100IU/kg',u:'EA',q:1,ea:1},{n:'에리스로포이에틴',u:'IU/kg',q:100,ea:.2}].map(cmEpT)");check('조혈 주사 용량은 용량 칸·이름·개수 칸에 적힌 그대로',ep==['1 mcg/kg','개수 칸 1','개수 칸 0.2','100IU/kg','100 IU/kg'],ep)
        z=await pg.evaluate("(()=>{const b=cmBuild({},true,['ckd']);return [b.d0,b.R.length,cmRef('la',true),cmRef('bp',false),!!cmRef('crea',true),cmBuild({lab:'깨짐',ck:'[1',rx:'x',shot:'{',man:'}'},false,['gi']).d0]})()");check('빈 기록·깨진 파일도 멈추지 않아요 · 고양이 심장·혈압은 기준을 지어내지 않아요',z==['',0,None,None,True,''],z)
        # ② 카드 ⋯ → 창 → 질환 고르면 목록에 들어감
        await pg.evaluate("S.room='care';render();pMore('p1')");check('카드 ⋯ 메뉴에 만성 관리',await pg.locator('#pmM [data-act=cmopen]').count()==1)
        await pg.click('#pmM [data-act=cmopen]');await pg.wait_for_selector('#cmC svg');await pg.click('#cmS [data-act=cmdz][data-k=ckd]');await pg.wait_for_timeout(200)
        c=(DB['rooms']['songpa-baro-care'].get('chronic') or {}).get('700');check('방에는 번호·이름·종·질환만 저장',c and c['nm']=='초코' and c['dz']=='ckd' and set(c)<={'nm','sp','dz','t'},c)
        t=await pg.evaluate(BODY);check('창: 수치·약·피하수액·앞뒤 비교가 한 표에',all(w in t for w in('크레아티닌','텔미사르탄','레날 어드밴스드','다베포이에틴','피하수액','집 피하수액','약이 바뀐 날','160cc','약 줄을 못 읽은 처방전','마지막 검사','재검')),t)
        t+=await pg.evaluate("document.querySelector('#cmPrec').textContent+document.querySelector('#cmTx').value");check('판단하는 말은 없어요(추천 검사·차트 글까지)',not re.search('효과가|악화|호전|부작용|때문에',t),t)
        bad=await pg.evaluate("[...document.querySelectorAll('#cmC svg')].filter(s=>/NaN|undefined|width=\"-/.test(s.innerHTML)).map(s=>s.id)");check('그래프에 깨진 숫자가 없어요',bad==[],bad)
        await pg.click('#cmM_crea',position={'x':10,'y':20});await pg.mouse.move(5,5);tip=await pg.evaluate("[CM.md.d,document.querySelector('#cmC').innerText]");check('그래프를 누르면 그날 값이 값 칸에 모여요',tip[0]==D(200) and '1 mg/kg SID' in tip[1] and '2.4' in tip[1] and '값' in tip[1],tip)
        if OUT: await pg.evaluate("document.querySelector('#cmS').style.maxHeight='none'");await pg.locator('#cmS').screenshot(path=OUT+'/pc.png');await pg.evaluate("document.querySelector('#cmS').style.maxHeight=''")
        # ③ 직접 넣기: 적던 글자가 방 신호에 안 지워짐 · 저장 · 고치기 · 지우기
        await pg.click('#cmH [data-act=cmdw][data-k=in]');await pg.click('#cmDw [data-act=cmdw][data-k=ed]');await pg.click('#cmE [data-act=cmk][data-k=epo]');await pg.select_option('#cmE [data-cm=n]','에리스로포이에틴');await pg.fill('#cmE [data-cm=q]','100');u=await pg.evaluate("[cmTx({k:'epo',n:'에리스로포이에틴',q:'100'})(),cmTx({k:'epo',n:'다베포이에틴',q:'1'})(),cmBuild({man:JSON.stringify({id:'e1',k:'epo',f:todayStr(),n:'에리스로포이에틴',q:'100'})},false,['ckd']).J[0].ev[0].tx]");check('에리스로포이에틴은 IU/kg, 다베포이에틴은 mcg/kg',u==['에리스로포이에틴 100 IU/kg','다베포이에틴 1 mcg/kg','100 IU/kg'],u);await pg.select_option('#cmE [data-cm=n]','다베포이에틴');await pg.fill('#cmE [data-cm=q]','0,5');await pg.evaluate("applyEv(ST.chronic,{path:'/700/t',data:1},false);softRender();render()");await pg.wait_for_timeout(400)
        check('다른 기기 소식이 와도 적던 것은 그대로',await pg.input_value('#cmE [data-cm=q]')=='0,5')
        await pg.fill('#cmE [data-cm=f]',D(3));await pg.click('#cmE [data-act=cmsave]');await pg.wait_for_timeout(300);P=SV['post'][-1];check('조혈 주사 넣기(쉼표는 점으로)',P['no']=='700' and P['k']=='epo' and P['f']==D(3) and P['q']=='0.5' and 'by' not in P,P)
        t=await pg.evaluate(BODY);check('넣으면 바로 보여요','0.5 mcg/kg' in t and '넣었어요' in t,t[-900:])
        await pg.fill('#cmE [data-cm=f]',D(3));await pg.click('#cmE [data-act=cmsave]');await pg.wait_for_timeout(150);check('같은 날 같은 주사는 두 번 안 들어가요','이미 있어요' in await pg.evaluate("document.querySelector('#cmMsg').innerText"))
        await pg.click(f"#cmE [data-act=cmed][data-k={P['id']}]");await pg.fill('#cmE [data-cm=q]','');await pg.click('#cmE [data-act=cmsave]');await pg.wait_for_timeout(200);check('고치면 같은 id로(용량은 비워도 돼요)',SV['post'][-1]['id']==P['id'] and SV['post'][-1]['q']=='',SV['post'][-1])
        await pg.click(f"#cmE [data-act=cmdel][data-k={P['id']}]");await pg.wait_for_timeout(250);check('지우기',SV['post'][-1].get('del')==1 and '0.5 mcg/kg' not in await pg.evaluate(BODY))
        await pg.click('#cmE [data-act=cmk][data-k=lab]');await pg.fill('#cmE [data-cm=q]','abc');await pg.click('#cmE [data-act=cmsave]');check('숫자가 아니면 안 보내요','숫자' in await pg.evaluate("document.querySelector('#cmMsg').innerText"))
        await pg.evaluate("document.querySelectorAll('#cmE details').forEach(d=>d.open=true)");n=await pg.evaluate("CM.D.J.find(j=>j.n==='다베포이에틴').ev.length");await pg.click("#cmE [data-act=cmhide][data-k='inj:다베포이에틴']");await pg.wait_for_timeout(250)
        check('잘못 들어온 자동 기록 빼기',n==1 and SV['post'][-1]['k']=='hide' and not await pg.evaluate("CM.D.J.some(j=>j.n==='다베포이에틴')"),SV['post'][-1])
        await pg.evaluate("document.querySelectorAll('#cmE details').forEach(d=>d.open=true)");await pg.click("#cmE .cmit.off [data-act=cmdel]");await pg.wait_for_timeout(250);check('되돌리기',await pg.evaluate("CM.D.J.some(j=>j.n==='다베포이에틴')"))
        SV['pc']=500;await pg.fill('#cmE [data-cm=q]','150');await pg.click('#cmE [data-act=cmsave]');await pg.wait_for_timeout(300);check('저장이 안 되면 알려 주고 적은 것은 남아요',await pg.input_value('#cmE [data-cm=q]')=='150' and '저장하지 못했어요' in await pg.evaluate("document.querySelector('#toast').textContent"));SV['pc']=200
        # ④ 목록
        await pg.click('#cmS [data-act=cmx]');check('닫기',not await pg.evaluate("document.querySelector('#cmM').classList.contains('open')"))
        await pg.evaluate("S.room='ord';S.sel.ord=null;S.ordF='cm';render()");t=await pg.evaluate("document.querySelector('#list').innerText");OUT and await pg.screenshot(path=OUT+'/list.png');check('검사 화면 목록: 이름·질환·재검 지남',all(w in t for w in('초코','만성 신장병','재검','2일 지남')),t)
        await pg.evaluate("document.querySelector('#list [data-act=cmopen]').click()");await pg.wait_for_selector('#cmC svg');check('목록에서도 열려요',True);await pg.click('#cmS [data-act=cmx]')
        # ④-2 CCECAI
        A=lambda f,man='':pg.evaluate("([r,f,m])=>{const D=cmBuild({...r,man:m},false,['gi']),a=cmCcA(D,{f,v:{},base:''});return [a.ccb.s,a.ccw.s,a.ccw.t]}",[GI,f,man]);a=await A(D(0));check('자동: 알부민 1.95 → 1점, 체중 10→9.5(정확히 5%) → 2점 · 처방전 체중 12는 안 씀',a[:2]==['1','2'] and '10 → 9.5kg' in a[2],a)
        LB=lambda n,k,v:json.dumps({'id':'x%d%s'%(n,k),'k':'lab','f':D(n),'to':'','n':k,'q':str(v),'w':''})
        for v,w in((2.0,'0'),(1.5,'1'),(1.49,'2'),(1.2,'2'),(1.19,'3')): a=await A(D(0),LB(1,'alb',v));check(f'알부민 {v} → {w}점',a[0]==w,a)
        for v,w in((10,'0'),(10.4,'0'),(9.6,'1'),(9.0,'2'),(8.9,'3')): a=await A(D(0),LB(1,'wt',v));check(f'체중 10 → {v} = {w}점',a[1]==w,a)
        a=await pg.evaluate("r=>{const D=cmBuild({...r,man:''},false,['gi']);return [Object.values(cmCcA(D,{f:cmAdd(todayStr(),0),v:{}})).map(x=>x.s),cmCcA(cmBuild({lab:r.lab},false,['gi']),{f:todayStr(),v:{}}).ccw.s]}",GI);check('체중이 한 번뿐이거나 없으면 빈칸(0점이 아님)',a[1]=='',a)
        old=await pg.evaluate("r=>{const D=cmBuild(r,false,['gi']);D.M.alb[0].d=cmAdd(todayStr(),-15);const a=cmCcA(D,{f:todayStr(),v:{}}).ccb;D.M.alb[0].d=cmAdd(todayStr(),-14);return [a.s,a.t,cmCcA(D,{f:todayStr(),v:{}}).ccb.s]}",GI);check('14일보다 오래된 값은 날짜만 알려 주고 안 채움',old[0]=='' and '15일 전' in old[1] and old[2]=='1',old)
        k=await pg.evaluate("[CCK.map(k=>!!CMCC[k]),OSC.find(c=>c.t==='CCECAI').r.map(x=>x.k)]");check('항목 9개가 검진 화면과 같아요',all(k[0]) and len(k[1])==9 and set(k[1])==set(await pg.evaluate("CCK")),k)
        ROOM=DB['rooms']['songpa-baro-care'].setdefault('chronic',{});ROOM['701']={'nm':'나비','sp':'dog','dz':'gi'};ROOM['702']={'nm':'구름','sp':'dog','dz':'cus,thy'}
        await pg.evaluate("ST.chronic.v['701']={nm:'나비',sp:'dog',dz:'gi'};cmOpen('701')");await pg.wait_for_selector('#cmC svg');TAB=lambda k:pg.evaluate("k=>cmDwSet(k,1)",k);await TAB('cc');await pg.wait_for_selector('#cmCc .cmcb');CT=lambda:pg.evaluate("document.querySelector('#cmCc').innerText")
        t=await CT();check('처음엔 자동 2개만, 합계는 "지금까지" · 등급 없음','지금까지 3점' in t and '2/9 항목' in t and '다 채우면 등급' in t and '지난번(' in t,t)
        await pg.click('#cmCc [data-act=cmccsave]');check('알부민·체중만으로는 저장 안 함','한 가지는 골라' in await CT())
        for k,v in(('cca',1),('ccp',0),('ccv',2),('ccs',1),('ccf',0),('cce',0)): await pg.click(f'#cmCc [data-k={k}][data-v="{v}"]')
        t=await CT();check('빈칸이 있으면 0점으로 세지 않고 남은 것을 알려 줘요','8/9 항목' in t and '남은 것: 가려움' in t,t)
        await pg.click('#cmCc [data-k=ccr][data-v="0"]');t=await CT();check('다 채우면 합계와 등급','합계 7점' in t and '중등도' in t and '남은 것' not in t,t)
        await pg.click('#cmCc [data-k=ccw][data-v="0"]');check('자동 점수도 누르면 바뀜','합계 5점' in await CT());await pg.click('#cmCc [data-k=ccw][data-v="0"]');check('고른 것을 다시 누르면 빈칸','8/9 항목' in await CT());await pg.click('#cmCc [data-k=ccw][data-v="2"]')
        await TAB('ed');await pg.fill('#cmE [data-cm=q]','3.3');await pg.evaluate("render()");await TAB('cc')
        if OUT: await pg.evaluate("document.querySelector('#cmS').style.maxHeight='none'");await pg.locator('#cmS').screenshot(path=OUT+'/gi.png');await pg.evaluate("document.querySelector('#cmS').style.maxHeight=''")
        await pg.click('#cmCc [data-act=cmccsave]');await pg.wait_for_timeout(300);P=SV['post'][-1];check('점수 저장: 항목마다 남김',P['k']=='cc' and P['q']=='7' and len(P['w'])==9 and P['f']==D(0),P)
        check('점수를 저장해도 아래에 적던 글자는 그대로',await pg.input_value('#cmE [data-cm=q]')=='3.3');t=await CT();check('저장 안내·다시 열면 고치기','저장했어요' in t and '고친 점수 저장' in t,t)
        await pg.click('#cmCc [data-k=cca][data-v="2"]');await pg.click('#cmCc [data-act=cmccsave]');await pg.wait_for_timeout(300);check('같은 날 다시 저장하면 새로 안 만들고 고침',SV['post'][-1]['id']==P['id'] and SV['post'][-1]['q']=='8',SV['post'][-1])
        c=await pg.evaluate("[CM.D.M.cc.map(z=>[z.v,cmPn(z)]),document.querySelectorAll('#cmM_cc .cmpt2.h').length]");check('그래프: 빈칸 있는 점수(3/9)는 빈 동그라미',c==[[[12,8],[4,3],[8,0]],2] or c==[[[12,0],[4,3],[8,0]],1],c)
        await pg.fill('#cmCc [data-cc=f]',D(40));await pg.wait_for_timeout(100);t=await CT();check('저장한 날을 고르면 그 점수가 열림','지금까지 4점' in t and '3/9 항목' in t,t)
        ROOM['701']['sp']='cat';await pg.evaluate("CM.dirty=false;cmClose();ST.chronic.v['701'].sp='cat';cmOpen('701')");await pg.wait_for_selector('#cmC svg');check('고양이는 CCECAI를 안 물어요(강아지용)',await CT()=='');await pg.evaluate("cmClose()");ROOM['701']['sp']='dog'
        # ④-3 갑상선·쿠싱
        b2=await pg.evaluate("r=>{const b=cmBuild(r,false,['cus','thy']);return {M:b.M,R:b.R}}",EN);M=b2['M'];r1={x['n']:x for x in b2['R']}
        check('코르티솔은 하루에 잰 차례대로(첫 값·나중 값)',[x['v'] for x in M['cort']]==[1,2.1] and [x['v'] for x in M['cort2']]==[8.4] and '2.1 → 8.4' in M['cort'][1]['src'],M['cort'])
        check('기계가 <1.0으로 준 값은 그 표시도 남김','<1.0' in M['cort'][0]['src'],M['cort'][0])
        check('T4·fT4·TSH가 서로 안 섞임 · 심박·요비중은 검진에서',[M[k][0]['v'] for k in('t4','ft4','tsh','hr','sg')]==[.9,.8,.7,120,1.035],{k:M.get(k) for k in('t4','ft4','tsh')})
        check('트릴로스탄 하루 4 · 레보티록신 mcg는 mg로 · mg/cat은 글자로',r1['트릴로스탄']['s'][0]['v']==4 and r1['레보티록신']['s'][0]['v']==.04 and '2.5 mg/cat' in r1['메티마졸']['s'][0]['lb'] and all(r1[n]['on'] for n in('트릴로스탄','레보티록신','메티마졸')),r1)
        check('코르티솔은 참고범위를 안 그려요',await pg.evaluate("cmRef('cort',false)===null&&cmRef('cort2',false)===null&&!!cmRef('t4',true)"))
        await pg.evaluate("ST.chronic.v['702']={nm:'구름',sp:'dog',dz:'cus,thy'};cmOpen('702')");await pg.wait_for_selector('#cmC svg');t=await pg.evaluate(BODY);check('쿠싱·갑상선 화면',all(w in t for w in('코르티솔','그날 첫 값','같은 날 나중 값','T4','갑상선','트릴로스탄','ACTH 자극 전·후','칼륨')),t)
        if OUT: await pg.evaluate("document.querySelector('#cmS').style.maxHeight='none'");await pg.locator('#cmS').screenshot(path=OUT+'/cus.png');await pg.evaluate("document.querySelector('#cmS').style.maxHeight=''")
        await pg.evaluate("cmClose()")
        # ④-4 병원 기계의 실제 이름(12/28 인투벳 화면에서 확인) · 비율은 수치가 아님
        nk=await pg.evaluate("['ALKP','ALP-PS','V-T4','v-T4','V-COR','v-COR','Na+','K+','GOT/AST','GOT_AST','GPT/ALT','Na/K','Na_K','BUN/CREA','BUN_CRE','BUN/CRE-PS','ALB/GLOB','ALB_GLB','GOT_GPT'].map(n=>labKey(n)||'')")
        check('기계 이름 그대로 읽고, 비율(BUN/CRE·Na/K·ALB/GLB)은 수치로 안 읽음',nk==['alp','alp','t4','t4','cort','cort','na','k','ast','ast','alt']+['']*8,nk)
        rt=await pg.evaluate("([t,l])=>{const M=cmBuild({lab:JSON.stringify({x:{t,items:l}})},false,['thy','cus']).M;return Object.fromEntries(Object.entries(M).map(([k,v])=>[k,v[0].v]))}",[MS(5),{'BUN-PS':'31.1','CRE-PS':'0.63','BUN_CRE':'49.4','Na+':'145','K+':'5.1','Na_K':'28.4','ALB-PS':'3.0','ALB_GLB':'0.9','ALKP':'601','V-COR':'1.2','V-T4':'0.6','VC-TSH':'0.4'}])
        check('비율이 같이 와도 원래 수치가 안 바뀜',rt=={'bun':31.1,'crea':.63,'na':145,'k':5.1,'alb':3,'alp':601,'cort':1.2,'t4':.6,'tsh':.4},rt)
        un=await pg.evaluate("t=>{const D=cmBuild({lab:JSON.stringify({x:{t,items:{'v-CORT2':'3.1','MCV':'70','BUN-PS':'20','<b>x':'1'}},y:{t:t-864e5*3,items:{'MCV':'60'}}})},false,['cus']);return [Object.keys(D.UN).sort(),D.UN.MCV.v,cmUnH(D)]}",MS(5))
        check('못 알아본 기계 이름은 마지막 값과 함께 그대로 보여 줘요',un[0]==['<b>x','MCV','v-CORT2'] and un[1]=='70' and '&lt;b&gt;x' in un[2] and '이름 3' in un[2],un)
        lo=await pg.evaluate("['v-COR','vc-COR','v-CORT','vc-TSH','cTSH','v-TSH','v-FT4','fT4'].map(n=>{const D=cmBuild({lab:JSON.stringify({x:{t:Date.now()-864e5,items:{[n]:'1.1'}}})},false,['cus']);return Object.keys(D.M).join()})")
        check('인투벳과 다른 표기도 읽음',lo==['cort']*3+['tsh']*3+['ft4']*2,lo)
        check('TSH 참고범위 0~0.5는 강아지만',await pg.evaluate("cmRef('tsh',false)[1]===.5&&cmRef('tsh',true)===null"))
        # ⑤ 못 받을 때
        for code,w in((404,'새 버전이 아니에요'),(401,'승인되지 않았어요'),(0,'병원 와이파이에서만')):
            SV['code']=code;await pg.evaluate("cmOpen('700')");await pg.wait_for_selector('.cmerr');t=await pg.evaluate(BODY);check(f'못 받을 때 안내({code or "연결 안 됨"})',w in t and '기록 없음' not in t,t);await pg.evaluate("cmClose()")
        SV['code']=200;await pg.context.close()
        # ⑥ 폰·어두운 화면
        for w,h,dk in((390,844,False),(390,844,True),(820,1180,True)):
            pg=await op(w,h,dk);await pg.evaluate("cmOpen('700')");await pg.wait_for_selector('#cmC svg');o=await pg.evaluate("[document.documentElement.scrollWidth-innerWidth,...['#cmS','#cmB'].map(q=>(e=>e.scrollWidth-e.clientWidth)(document.querySelector(q)))]");check(f'{w}px{" 어두운 화면" if dk else ""}: 옆으로 안 넘쳐요',max(o)<=0,o)
            await pg.evaluate("CM.no='';cmOpen('701')");await pg.wait_for_selector('#cmC svg');await pg.evaluate("cmDwSet('cc',1)");await pg.wait_for_selector('#cmCc .cmcb');o=await pg.evaluate("Math.max(...['#cmS','#cmDw .czdb'].map(q=>(e=>e.scrollWidth-e.clientWidth)(document.querySelector(q))))");check(f'{w}px CCECAI도 옆으로 안 넘쳐요',o<=0,o)
            if OUT: await pg.evaluate("document.querySelector('#cmS').style.maxHeight='none'");await pg.locator('#cmS').screenshot(path=f'{OUT}/w{w}{"d" if dk else ""}.png')
            await pg.context.close()
        await b.close()
    print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAIL');sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
