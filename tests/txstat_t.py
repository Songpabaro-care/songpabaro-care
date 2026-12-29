# 📊 처치내역 세어 보기: 항목별 횟수·가격, 같은 날 함께 한 검사 짝, 5번보다 적으면 기타, 이름·번호·날짜가 화면·복사 글에 없음, 아무 데도 안 보냄
# 저장소 폴더에서 `python3 -m http.server 8123` 후 실행 (자료는 모두 가짜) · 화면을 저장하려면 뒤에 폴더 이름
import asyncio,re,sys,json
OUTD=sys.argv[1] if len(sys.argv)>1 else ''
src=open('tests/ivxls_t.py',encoding='utf-8').read().split("\nOWN='홍길동가짜'")[0];exec(src)
ok=True
def check(n,c,x=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+('' if c else ' → '+str(x)[:900]),flush=True)
    if not c: ok=False
H0=['선택','고객번호','','','동물번호','동물명','나이','성별','종','품종','작성일자','작성시간','TX','Qty','Unit','Price/1','Total Price','Sign','상태']
OWN,TEL,VET='홍길동가짜','010-0000-1234','가짜담당'
def T(no,nm,d,n,p='9,000',q='1',st='정상',tm='13:31:08'): return ['False','40'+no,OWN,TEL,no,nm,'10년','Male','Canine','푸들',d,tm,n,q,'회',p,p,VET,st]
CBC,CHEM,XR='검사-혈액(혈구)-CBC','검사-혈액(혈청)-Chemistry(항목당)','검사-X-ray-단순방사선-흉부'
A=[]
for i in range(8):
    no,d=str(7100+i),D(30+i);A+=[T(no,'초코',d,CBC,'30,000'),T(no,'초코',d,CHEM,'8,000','6')]
    if i<6: A.append(T(no,'초코',d,XR+('(~10kg)' if i<4 else '(20kg이상)'),'40,000' if i<4 else '55,000'))
A+=[T('7100','초코',D(30),CBC,'0',tm='15:00:00')]                                   # 같은 날 두 번 = 횟수 2, 짝은 1 · 0원은 가격에서 뺌
A+=[T('7200','나비',D(9),'처치-피하수액')]*5+[T('7200','나비',D(9),CBC,'30,000')]     # 처치는 짝에 안 넣음
A+=[T('7200','나비',D(9),'검사-희귀검사')]*4+[T('7201','구름',D(8),'검사-분변검사',st='취소')]*6
A+=[T('7202','뭉치',D(8),f'{OWN} 보호자 상담')]*6+[T('7202','뭉치',D(8),'뭉치 미용')]*6+[T('7202','뭉치',D(8),'전화 '+TEL)]*6+[T('','',D(8),'검사-분변검사'),T('7203','별이','날짜아님','검사-분변검사')]
F1=xlsx('비밀이름_2026-01-01.xlsx',[H0]+A);F2=xlsx('b.xlsx',[H0]+A[:9]+[T('7300','콩이',D(5),CBC,'30,000')]);RX=xlsx('r.xlsx',[['동물번호','RX','작성일자','EA'],['1','약',D(1),'1']]);NP=xlsx('n.xlsx',[['동물번호','일자','TX']]+[['1',D(i),CBC] for i in range(5)])
async def main():
    DB.clear();DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"간호폰","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"p1":{"id":"p1","name":"초코","chartNo":"7100","species":"dog","category":"외래","logs":[]}}}}});errs=[];req=[]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');cx=await b.new_context(viewport={'width':430,'height':932});await cx.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8123');pg=await cx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:req.append((r.method,r.url,r.post_data or '')))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_function("typeof OKD!=='undefined'&&OKD&&S.p.care.length",timeout=20000)
        await pg.evaluate("S.room='ord';S.ordF='cm';S.sel.ord=null;render()");await pg.click('[data-act=xlopen]');await pg.click('[data-act=xtopen]');await pg.wait_for_timeout(500)
        async def pick(*f): await pg.set_input_files('#xtF',list(f));await pg.wait_for_function("!XL.busy",timeout=20000)
        txt=lambda:pg.inner_text('#cmS')
        st0=await pg.evaluate("JSON.stringify([Object.entries(localStorage),Object.entries(sessionStorage)])");db0=json.dumps(DB,sort_keys=True,default=str);n0=len(req)
        await pick(F1);x=await pg.evaluate("XL.xt");I={y['n']:y for y in x['items']}
        check('항목별 횟수: 체중 구간은 합치고 많은 순',[(y['n'],y['c']) for y in x['items']]==[(CBC,10),(CHEM,8),(XR,6),('처치-피하수액',5)],x['items'])
        check('가격: 가장 흔한 값과 범위 · 0원은 빼고 · 한 개 값',(I[CBC]['p'],I[CHEM]['p'],I[XR]['p'],I[XR]['lo'],I[XR]['hi'])==(30000,8000,40000,40000,55000),I)
        check('5번보다 적은 항목과 이름·전화가 적힌 항목은 기타',x['etc']=={'k':1,'c':22},x['etc'])
        check('취소·못 읽은 줄은 빼요',(x['can'],x['bad'],x['rows'])==(6,2,51),x)
        check('같은 아이·같은 날 검사 짝만 세요',[(y['a'],y['b'],y['c']) for y in x['pairs']]==[(CBC,CHEM,8),(CBC,XR,6),(CHEM,XR,6)],x['pairs'])
        t=await txt();await pg.click('[data-act=xtcopy]');await pg.wait_for_timeout(300);c=await pg.evaluate("navigator.clipboard.readText()")
        html=await pg.inner_html('#cmS');BAN=['초코','나비','구름','뭉치','별이','콩이',OWN,TEL,VET,'비밀이름','희귀','미용']+[str(n) for n in (7100,7200,7202,407100)]+[D(i) for i in (5,8,9,30,33)]
        check('화면에 이름·번호·날짜·파일 이름이 없어요',not [w for w in BAN if w in t or w in html] and not re.search(r'\d{4}-\d\d-\d\d',t),[w for w in BAN if w in html])
        check('복사 글은 항목 이름과 횟수만 · 가격도 없음',c.replace('\r','')==f"[항목별 횟수]\n{CBC}\t10\n{CHEM}\t8\n{XR}\t6\n처치-피하수액\t5\n기타\t22\n\n[같은 날 함께 한 검사]\n{CBC} + {CHEM}\t8\n{CBC} + {XR}\t6\n{CHEM} + {XR}\t6",c)
        if OUTD: await pg.evaluate("document.querySelectorAll('.toast').forEach(x=>x.remove())");await pg.screenshot(path=OUTD+'/txstat.png')
        await pick(F1,F2);x=await pg.evaluate("XL.xt");check('기간이 겹친 엑셀을 같이 골라도 한 번만',x['items'][0]['c']==11 and x['rows']==52,x)
        await pick(NP);t=await txt();check('가격 칸이 없으면 없다고 해요','가격 칸이 없어요' in t and CBC in t,t)
        await pick(RX);t=await txt();check('처치내역이 아니면 아무것도 안 보여요','처치내역(TX) 엑셀이 아닌' in t and await pg.locator('#xtI').count()==0,t)
        m=await pg.evaluate("""()=>{const R=[["동물번호","일자","TX"]];for(let d=0;d<5;d++)for(let i=0;i<12;i++)R.push([String(d+1),"2026-01-0"+(d+1),"검사-"+String.fromCharCode(65+i)]);const t=xtCount([[R,xlKind(R)]]);return[t.pairs.length,t.more]}""");check('짝은 많은 순 50개까지',m==[50,16],m)
        w=await pg.evaluate("['진찰비(10kg~20kg)','심장(재진,~10kg)','흉부(~10kg, 호기포함)','복부(20kg이상)','드레싱(30kG~)','일반(10k~20kg)','컨베니아(5kg이상 1kg당)','복부(3컷)','Chemistry(항목당)'].map(xtNm)")
        check('체중 구간만 떼고 다른 설명은 남겨요',w==['진찰비','심장(재진)','흉부(호기포함)','복부','드레싱','일반','컨베니아(5kg이상 1kg당)','복부(3컷)','Chemistry(항목당)'],w)
        await pick(F1);await pg.wait_for_timeout(1500);n=[r for r in req[n0:] if r[0]!='GET' and 'signUp' not in r[1] and 'token' not in r[1]]
        leak=[r for r in req[n0:] if re.search('CBC|Chemistry|7200|/iv\\?',r[1]+r[2])]
        check('세는 동안 서버 PC·Firebase로 아무것도 안 보내요',not leak and not n and json.dumps(DB,sort_keys=True,default=str)==db0,(leak,n))
        check('브라우저에도 저장하지 않아요',await pg.evaluate("JSON.stringify([Object.entries(localStorage),Object.entries(sessionStorage)])")==st0)
        await pg.click('[data-act=cmx]');check('창을 닫으면 없어져요',await pg.evaluate("!XL.xt&&!document.querySelector('#xtI')"))
        await b.close()
    check('화면 오류 없음',not errs,errs);print('errors',errs);print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
