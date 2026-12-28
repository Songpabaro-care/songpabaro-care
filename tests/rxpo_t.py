# 💊 처방 화면은 PO(먹는 약) 줄만 계산해 봐요 (12/28 코드맨): 추가조제·주사·보조제·SID 때문에 멀쩡한 처방이 "문제"로 뜨지 않는지,
#    그래도 진짜 잘못 읽힌 PO 약·많은 용량·고양이 금기약은 그대로 알리는지, 줄이 처방전에서 사라지지 않는지, 재고로는 PO 약만 보내는지
# `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜)
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
def I(n,u,q,qt,ea,dy,tt,rt='PO',**k): return dict({'n':n,'u':u,'q':q,'qt':qt,'ea':ea,'dy':dy,'tt':tt,'rt':rt},**k)
def R(id,no,nm,items,**k): return dict({'id':id,'no':no,'nm':nm,'ow':'김○수','t':'2026-12-28T10:01:00','sp':'Canine','sx':'Spayed Female','age':'7Y','bw':6,'days':3,'items':items,'v':'2026-12-26-a'},**k)
CAT={'sp':'Feline','bw':4}
OKP=I('Famotidine 10mg','mg/kg',.5,18,1.8,2,6)
FEE=I('추가조제','',1,1,1,1,1,'');INJ0=I('Maropitant inj 10mg/ml','mg/kg',0,0,1,1,1,'SC');INJ1=I('Cefazolin inj 1g','mg/kg',1,1,1,1,1,'IV');GOODS=I('넥카라 5호','EA',1,1,1,1,1,'')
NOPO='PO가 아니라서 계산·용량은 안 봤어요'
# (설명, 약 줄, 처방, 알림 단계 0·1·2, 회색 글에 있어야 할 말('' = 회색 글 없음, None = 안 봄))
QUIET=[
 ('추가조제 · 1 1 1 1 1',FEE,{},''),('추가조제인데 경로에 PO가 적힘',dict(FEE,rt='PO'),{},''),('추가 조제료 3일 (SID)',dict(FEE,n='추가 조제료 3일 (SID)',tt=9),{},''),
 ('추가조제(SID) · 숫자 칸이 모자람',I('추가조제(SID)','',1,1,1,'','',''),{},''),('추가조제 · 숫자를 못 나눔',I('추가조제','','','','','','','',raw='1 - - 1 1'),{},'읽은 글자: 1 - - 1 1'),
 ('주사 SC · 용량 0',INJ0,{},NOPO),('주사 IV · 손으로 적은 1',INJ1,{},NOPO),('주사 IM · 용량 칸이 빔',I('Vitamin B inj','ml','','',1,1,1,'IM'),{},'빈 칸이 있어'),
 ('주사 줄의 숫자를 못 나눔',I('Maropitant inj 10mg/ml','','','','','','','',raw='mg/kg - - 1 1 SC'),{},'읽은 글자: mg/kg - - 1 1 SC'),
 ('넥카라 · 경로 없음',GOODS,{},''),('연고 · 외용',I('Mupirocin 연고','g',1,1,1,2,6,'외용'),{},NOPO),('안약 · OU',I('Tobramycin 점안액 5ml','EA',1,1,1,3,21,'OU'),{},NOPO),
 ('고양이 멜록시캄 주사 · 횟수가 안 적힘(처방은 5일)',I('Meloxicam inj 5mg/ml','mg/kg',0,0,1,0,0,'SC'),dict(CAT,days=5),NOPO),
 ('보조제 · 정(T) 단위에 함량이 이름에 있음',I('간보조제 225mg','T',1,6,6,2,6),{},'T 단위라'),('보조제 · 용량은 0, 알 수만 적음',I('관절보조제 500mg','mg/kg',0,0,6,2,6),{},None),
 ('SID 프레드니솔론 3일 (처방은 5일)',I('SID Prednisolone 5mg','mg/kg',1,18,3.6,1,3,uf='sid'),{'days':5},None),('EOD 약 2번 (처방은 4일)',I('Prednisolone 5mg','mg/kg',1,12,2.4,1,2,uf='eod'),{'days':4},None),
 ('한 번만 먹는 약 (처방은 7일)',I('Maropitant 16mg','mg/kg',2,12,.75,1,1),{'days':7},None),('정상 PO(용량도 봐요)',OKP,{},'0.5~1 mg/kg 안'),('실제로 계산된 정상 주사',I('Maropitant inj 10mg/ml','mg/kg',1,18,1.8,1,3,'SC'),{},'1~2 mg/kg 안')]
LOUD=[
 ('PO · 알 수가 틀림',dict(OKP,ea=9.9),{},1,'알 수 9.9'),('PO · 총 횟수가 틀림',dict(OKP,tt=2),{},1,'총 횟수 2'),('PO · 숫자 칸이 모자람',dict(OKP,dy='',tt=''),{},1,'숫자 칸이 모자라요'),('PO · 총량이 많이 다름',dict(OKP,qt=900,ea=90),{},1,'총 900mg'),
 ('PO · 숫자를 못 나눔(정 단위)',I('간보조제 225mg','','','','','','','',raw='T 1/2 - - 2 6 PO'),{},1,'숫자를 못 읽었어요'),('PO · 숫자를 못 나눔',I('Famotidine 10mg','','','','','','','',raw='mg/kg 1/2 - - 2 6 PO'),{},1,'숫자를 못 읽었어요'),('po(작은 글씨)',dict(OKP,ea=9.9,rt='po'),{},1,'알 수 9.9'),("P.O.",dict(OKP,ea=9.9,rt='P.O.'),{},1,'알 수 9.9'),("경로가 잘려 'P'만",dict(OKP,ea=9.9,rt='P'),{},1,'알 수 9.9'),
 ('경로가 없고 mg/kg 숫자가 모자람(PO까지 잘렸을 수 있음)',dict(OKP,dy='',tt='',rt=''),{},1,'숫자 칸이 모자라요'),('경로가 없고 mg/kg 숫자를 못 나눔',I('Famotidine 10mg','','','','','','','',raw='mg/kg 1/2 - - 2'),{},1,'숫자를 못 읽었어요'),
 ("경로 칸에 PO 대신 'SID'가 읽힘(칸이 밀림)",dict(OKP,dy='',tt='',rt='SID'),{},1,'숫자 칸이 모자라요'),('추가조제가 붙은 진짜 PO 약',dict(OKP,n='추가조제 Famotidine 10mg',ea=9.9),{},1,'알 수 9.9'),('약 두 개가 한 줄로 붙음(경로와 상관없이)',dict(INJ1,n='SID Prednisolone 5mg mg/kg sid     1     18    3.6   1   3 PO Cefazolin inj 1g'),{},1,'한 줄로 붙어'),
 ('PO · 용량이 많음',I('Famotidine 20mg','mg/kg',3,108,5.4,2,6),{},2,'배예요'),('주사라도 체중으로 계산된 총량이면 용량을 봄',I('Meloxicam inj 5mg/ml','mg/kg',2,12,2.4,1,1,'SC'),{},2,'배예요'),
 ('고양이 금기약은 PO가 아니어도',I('Permethrin 외용','mg/kg',1,1,1,1,1,'외용'),CAT,2,'금기약'),('고양이에게 쓰면 안 되는 약 주사',I('Azathioprine inj 50mg','mg/kg',1,1,1,1,1,'IV'),CAT,2,'쓰면 안 되는 약'),
 ('고양이 멜록시캄 주사 3번',I('Meloxicam inj 5mg/ml','mg/kg',0,0,1,1,3,'SC'),CAT,1,'3일치예요')]
ROW="""r=>{const J=rxvJudge(r)[0],K=rxvCheck(r)[0],N=rxnInfo(r);return{lv:N.lv,w:rxvWorst(r),ck:K.join(' / '),j:J.lv,msg:J.msg||'',own:rxvOwn(r.items[0],r)}}"""
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True;errs=[]
    def check(n,c,x=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:600]),flush=True)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def op(w,h,lst,resp=None):
            ctx=await b.new_context(viewport={'width':w,'height':h},has_touch=w<761);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            pg.S=S={'list':[{'q':i+1,'at':99-i,'r':x} for i,x in enumerate(lst)],'used':[],'del':[],'resp':resp or {'ok':1,'dry':0,'n':1,'unk':0,'skip':0}}
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            H={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
            async def rx(route):
                r=route.request
                if r.method=='POST' and r.url.endswith('/rx/used'): S['used'].append(json.loads(r.post_data));return await route.fulfill(json=S['resp'],headers=H)
                if r.method=='POST' and r.url.endswith('/rx/del'): S['del']+=json.loads(r.post_data)['q'];return await route.fulfill(json={'ok':1},headers=H)
                await route.fulfill(json={'ok':1,'hb':{'age':5,'st':'ok'},'st':{},'done':[],'list':[x for x in S['list'] if x['q'] not in S['del']]},headers=H)
            await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD",timeout=20000);await pg.wait_for_timeout(300)
            # 7초 되돌리기는 0.4초로 줄여서 봐요
            await pg.evaluate("(()=>{const o=setTimeout;window.setTimeout=(f,ms,...a)=>o(f,ms===7000?400:ms,...a);S.devShared=false;S.devName='간호폰'})()")
            await pg.evaluate("rxvOpen()")
            if lst: await pg.wait_for_function("document.querySelectorAll('#rxv .rxv-pt').length>0",timeout=20000)
            return pg
        tx=lambda pg:pg.evaluate("document.querySelector('#rxv').innerText")
        # ① 줄마다: 조용해야 할 것 / 그대로 알려야 할 것
        async def rules():
            pg=await op(900,900,[])
            for n,it,k,g in QUIET:
                r=await pg.evaluate(ROW,R('q'+n,'1','초코',[it],**k));check('조용: '+n,r['lv']==0 and r['w']==0 and r['ck']=='' and (g is None or (r['msg']=='' if g=='' else g in r['msg'])),r)
            for n,it,k,lv,g in LOUD:
                r=await pg.evaluate(ROW,R('l'+n,'1','초코',[it],**k));check('알림: '+n,r['lv']==lv and r['w']==lv and g in r['ck']+r['msg'],r)
            O=lambda n:pg.evaluate("([i,r])=>rxvOwn(i,r)",[next(x[1] for x in QUIET+LOUD if x[0].startswith(n)),R('o','1','초코',[],**next(x[2] for x in QUIET+LOUD if x[0].startswith(n)))])
            check('일수가 다른 약은 며칠치인지 적어 줘요(EOD는 몇 번인지)',[await O(x) for x in ('SID 프레','EOD 약','한 번만')]==['이 약은 3일치예요 · 처방 일수는 5일','이 약은 모두 2번이에요 · 처방 일수는 4일','이 약은 1일치예요 · 처방 일수는 7일'],[await O(x) for x in ('SID 프레','EOD 약','한 번만')])
            check('총 횟수가 진짜 틀린 줄·PO가 아닌 줄에는 안 적어요',[await O(x) for x in ('PO · 총 횟수','추가조제 · 1','주사 IV')]==['','',''])
            await pg.context.close()
        # ② 화면: 경고 없이 줄은 다 보여요(넓은 화면·폰)
        MIX=[OKP,I('SID Prednisolone 5mg','mg/kg',1,12,2.4,1,2,uf='sid'),FEE,INJ0,INJ1,GOODS,I('Maropitant inj 10mg/ml','','','','','','','',raw='mg/kg - - 1 1 SC')]
        async def sheet(w,h):
            pg=await op(w,h,[R('s1','70001','초코',MIX),R('s2','70002','나비',[dict(OKP,ea=9.9),FEE])]);t=await tx(pg)
            check(f'{w}px: 추가조제·주사·용품 줄도 처방전에 다 보여요',all(x['n'] in t for x in MIX) and '약 7개' in t,t)
            check(f'{w}px: 읽기 의심·경고·수의사 확인 안내가 없어요',not any(x in t for x in ('읽기 의심','읽기가 틀렸을','확인해 주세요\n','🟠','🔴')) and await pg.evaluate("document.querySelectorAll('#rxv .rxv-warn,#rxv .rxv-sh .alert:not(.rxv-mu2),#rxv .rxv-pt.on .rxv-bdg').length")==0,t)
            check(f'{w}px: 안 본 줄은 회색으로 안 봤다고 적어요(주사 3줄만 · 추가조제와 넥카라는 조용히)',t.count(NOPO)==3 and '읽은 글자: mg/kg - - 1 1 SC' in t,t.count(NOPO))
            check(f'{w}px: 일수가 다른 약은 📅 며칠치인지 보여요','📅 이 약은 2일치예요 · 처방 일수는 3일' in t,t)
            G=await pg.evaluate("[...document.querySelectorAll('#rxv .wm.gr')].map(e=>{const a=e.getBoundingClientRect(),p=document.querySelector('#rxv .rxv-paper').getBoundingClientRect();return [getComputedStyle(e).color,a.right<=p.right+1,e.scrollWidth<=e.clientWidth+1]})")
            check(f'{w}px: 회색 글이고 종이 밖으로 안 나가요',len(G)==4 and all(g[0]=='rgb(102, 102, 102)' and g[1] and g[2] for g in G) and await pg.evaluate("document.querySelector('#rxv').scrollWidth<=innerWidth"),G)
            await pg.evaluate("[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('나비')).click()");t=await tx(pg)
            check(f'{w}px: 같은 처방에 진짜 틀린 PO 약이 있으면 그 약만 알려요','알 수 9.9' in t and t.count('⚠️ 읽기 의심')==1 and '종이 처방전과 꼭 맞춰' in t,t);await pg.context.close()
        # ③ 다 지었어요: 확인 창 없이 끝나고, 재고로는 PO 약만
        async def stock():
            async def one(items,resp=None,ck=None):
                pg=await op(820,1000,[R('u1','80001','초코',items)],resp);await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");t0=await tx(pg)
                for _ in range(60):
                    if pg.S['del']: break
                    await pg.wait_for_timeout(100)
                await pg.wait_for_timeout(250);t=await tx(pg);S=pg.S;await pg.context.close();return S,t0,t
            PH=I('Phenobarbital inj 100mg/ml','mg/kg',0,0,1,1,1,'IV')
            A,B,C,D=await asyncio.gather(one([dict(OKP,n="추가조제 Famotidine 10mg"),I("SID Prednisolone 5mg","mg/kg",1,18,3.6,1,3,uf="sid"),FEE,INJ1,GOODS,PH]),one([INJ1,FEE]),one([FEE]),one([OKP,INJ1],{'ok':1,'dry':1,'n':1,'unk':0,'skip':0}))
            S,t0,t=A;check('추가조제·주사가 섞여도 [다 지었어요]가 바로 끝나요(수의사 확인 창이 안 떠요)','수의사' not in t0 and '7초 뒤 재고에서 빼요' in t0,t0)
            check('재고로는 PO 약만 보내요(이름 앞에 붙은 추가조제는 떼고, SID는 그대로) · 페노바르비탈은 나간 기록 때문에 주사여도 보내요',len(S['used'])==1 and S['used'][0]['items']==[{'n':'Famotidine 10mg','ea':1.8},{'n':'SID Prednisolone 5mg','ea':3.6},{'n':'Phenobarbital inj 100mg/ml','ea':1}] and set(S['used'][0])=={'k','by','items'},S['used'])
            check('안 뺀 줄이 몇 개인지 알려요(추가조제는 안 세요)','약장 앱 재고에서 뺐어요 · PO가 아닌 2줄은 안 뺐어요' in t,t)
            S,t0,t=B;check('PO 약이 없는 처방은 재고에 안 보내고 지워요',S['used']==[] and S['del']==[1] and '7초 뒤 화면에서 지워요' in t0 and 'PO가 아닌 1줄은 재고에서 안 뺐어요' in t,(S['used'],S['del'],t0,t))
            S,t0,t=C;check('추가조제만 있으면 조용히 지워요',S['used']==[] and S['del']==[1] and '재고에서' not in t.split('처방전이 오면')[-1] and 'PO가 아닌' not in t,t)
            S,t0,t=D;check('시험 모드 안내에는 덧붙이지 않아요','시험 모드' in t and 'PO가 아닌' not in t,t)
        # ④ 🔔 알림: 추가조제·주사가 섞인 처방은 "문제 있는 처방"이 아니에요
        async def alarm():
            pg=await op(1366,800,[]);await pg.evaluate("rxvClose()")
            c=await pg.evaluate("([a,b])=>{qls('rxn','all');qls('use','lab');qls('screen','lab');rxnShow(a,['q1@1'],RXNW.clinic);rxnShow(b,['q2@1'],RXNW.clinic);return [...document.querySelectorAll('#rxn .rc')].map(e=>e.innerText.replace(/\\s+/g,' '))}",[R('a1','90001','초코',MIX),R('a2','90002','나비',[dict(OKP,ea=9.9),FEE])])
            check('추가조제·주사가 섞인 처방은 보통 새 처방 카드, 틀린 PO 약이 있으면 확인 카드',len(c)==2 and '새 처방 · 초코' in c[0] and '처방 확인하세요 · 나비' in c[1],c);await pg.context.close()
        await asyncio.gather(rules(),sheet(900,1100),sheet(360,740),stock(),alarm())
        check('자바스크립트 오류 없음',not errs,errs);await b.close()
    print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
