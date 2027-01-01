# 🩺 Plan의 0원 검사 묶음(마취전검사·건강검진 실버/골드/프리미엄) → 병원 표대로 혈청화학 자동 선택, 1살 미만은 간 ALP→AST (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/planpkg_t.py
import json,re,asyncio,time,sys
from playwright.async_api import async_playwright
DB={}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if isinstance(o,list):
            k=int(k)
            if k>=len(o): return None
            o=o[k];continue
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1)
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(content_type='application/json',body=json.dumps(get(path)))
    body=r.post_data
    if r.method=='POST':
        key='-N%d'%int(time.time()*1000);setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
now=int(time.time()*1000)
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
EXP={
 ("고양이 건강검진 실버","cat",5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU",
 ("고양이 건강검진 실버","cat",0.5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU",
 ("개 건강검진 실버","dog",5):"ALT ALP BUN CRE TP ALB TG TCHO GLU",
 ("개 건강검진 실버","dog",0.5):"ALT AST BUN CRE TP ALB TG TCHO GLU",
 ("마취전검사","dog",5):"ALT ALP BUN CRE ALB GLU",
 ("마취전검사","dog",0.5):"ALT AST BUN CRE ALB GLU",
 ("마취전검사","cat",5):"ALT ALP BUN CRE TP ALB GLU",
 ("마취전검사","cat",0.5):"ALT AST BUN CRE TP ALB GLU",
 ("건강검진 골드","dog",0.5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU",
 ("고양이 건강검진 골드","dog",5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU v-AMYL v-LIP",
 ("건강검진 프리미엄","cat",5):"ALT AST ALP GGT TBIL BUN CRE IP Ca TP ALB TG TCHO GLU CPK v-AMYL v-LIP",
 ("개 건강검진 프리미엄","cat",5):"ALT AST ALP GGT TBIL BUN CRE IP Ca TP ALB TG TCHO GLU CPK v-AMYL v-LIP",
 ("검사-건강검진-강아지-골드 할인","cat",5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU",
 ("검사-건강검진-고양이-실버","dog",5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU",
 ("검사-건강검진-강아지-프리미엄 할인","cat",5):"ALT AST ALP GGT TBIL BUN CRE IP Ca TP ALB TG TCHO GLU CPK v-AMYL v-LIP",
 ("Silver 검진 고양이","dog",5):"ALT AST ALP GGT BUN CRE IP Ca TP ALB TG TCHO GLU"}
COUNT={"마취전검사":None}
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1300,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        for (nm,sp,age),want in EXP.items():
            r=await pg.evaluate("""([n,sp,age])=>{const y=new Date().getFullYear(),m=new Date().getMonth()+1;const mo=Math.round(age*12);const d=new Date(y,m-1-mo,1);const p={species:sp,birth:age==null?'':d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')};
              const j={qx:500,rows:[{y:40,c:[{x:120,t:n},{x:500,t:'1'}]}]};const R=planParse(j,p);return [[...R.tests].join(' '),R.chem,R.raw[0]&&R.raw[0][0]]}""",[nm,sp,age])
            check('%s / %s / %s살 → 항목'%(nm,sp,age),set(r[0].split())==set(want.split()) and r[1]==len(want.split()),r)
        # 나이 모름 → 1살 이상 기준 + 확인 문구
        r=await pg.evaluate("""()=>{const R=planParse({qx:500,rows:[{y:40,c:[{x:120,t:'마취전검사'},{x:500,t:'1'}]}]},{species:'dog'});return [[...R.tests].join(' '),R.raw[0][0]]}""")
        check('나이 모름 → ALP 쓰고 확인 필요 문구','ALP' in r[0] and '확인 필요' in r[1],r)
        # 종 모름 → 아무것도 안 고르고 확인 필요
        r=await pg.evaluate("""()=>{const R=planParse({qx:500,rows:[{y:40,c:[{x:120,t:'건강검진 골드'},{x:500,t:'1'}]}]},null);return [R.tests.size,R.raw[0][0]]}""")
        check('종 모름 → 선택 없음 + 확인 필요',r[0]==0 and '확인 필요' in r[1],r)
        # 일반 줄은 그대로
        r=await pg.evaluate("""()=>{const R=planParse({qx:500,rows:[{y:40,c:[{x:120,t:'검사-털압주정'},{x:500,t:'1'}]},{y:80,c:[{x:120,t:'진찰비(~10kg)'}]}]},{species:'dog'});return [...R.tests].join(' ')}""")
        check('다른 Plan 줄은 영향 없음(혈압만)',r=='혈압',r)
        # 오더 창 묶음 버튼: 종 안 정하면 안내, 🐱 + 골드 → 15종, 다시 누르면 해제
        await pg.evaluate("qomOpen(null)");await pg.wait_for_timeout(300)
        await pg.click('[data-act=qpkg][data-v=go]');n=await pg.evaluate("Q.sel.size")
        check('종 모름 → 묶음 눌러도 선택 없음',n==0,n)
        await pg.click('[data-act=qpkgsp][data-v=cat]');await pg.click('[data-act=qpkg][data-v=go]')
        r=await pg.evaluate("[Q.sel.size,Q.chemN,Q.sel.has('v-AMYL')]");check('고양이 골드 → 15종(AMYL·LIP 포함)',r==[15,15,True],r)
        await pg.click('[data-act=qpkgsp][data-v=dog]');r=await pg.evaluate("[Q.sel.size,Q.sel.has('v-AMYL')]");check('강아지로 바꾸면 13종',r==[13,False],r)
        await pg.click('[data-act=qpkg][data-v=go]');r=await pg.evaluate("[Q.sel.size,Q.chemN]");check('다시 누르면 해제',r==[0,0],r)
        # 실제 청구: 묶음(0원) + Chemistry(항목당) 13개 → 목표 13 (26 아님), 순서 바꿔도 같게
        for rows in (["검사-건강검진-강아지-골드 할인","검사-혈액(혈청)-Chemistry(항목당)"],["검사-혈액(혈청)-Chemistry(항목당)","검사-건강검진-강아지-골드 할인"]):
            r=await pg.evaluate("""(rows)=>{const j={qx:500,rows:rows.map((t,i)=>({y:40*i,c:[{x:120,t},{x:500,t:i==(rows[0].includes('Chem')?0:1)?'13':'1'}]}))};const R=planParse(j,{species:'dog'});return [R.tests.size,R.chem]}""",rows)
            check('청구 묶음+Chem 13개 → 고른 13 · 목표 13',r==[13,13],r)
        # 간 4종·신장 4종 청구 항목(12/28 인투벳 화면) → 앱의 같은 묶음
        L,K='검사-혈액(혈청)-Chemistry(간4종)','검사-혈액(혈청)-Chemistry(신장 4종)';LI='ALT AST ALP GGT'.split();KI='BUN CRE IP Ca'.split()
        go=lambda rows:pg.evaluate("(rows)=>{const R=planParse({qx:500,rows:rows.map((r,i)=>({y:40*i,c:[...[].concat(r[0]).map((t,k)=>({x:120+k*150,t})),{x:500,t:String(r[1])}]}))},{species:'dog'});return [[...R.tests],R.chem,R.raw.map(x=>x[0])]}",rows)
        for n,rows,want,cnt in (('간4종',[[L,1]],LI,4),('신장 4종',[[K,1]],KI,4),('간4종 + 신장 4종 → 8개',[[L,1],[K,1]],LI+KI,8),('두 칸으로 나뉘어 읽힘',[[['검사-혈액(혈청)-Chemistry(신장','4종)'],1]],KI,4),('글자가 조금 깨짐',[['검사-혈액(혈청)-Chemistry(갼 4증)',1],['검사-일역(혈청)-Chernistry(신잠4종)',1]],LI+KI,8),('항목당 2개가 따로 있으면 더함',[[L,1],['검사-혈액(혈청)-Chemistry(항목당)',2]],LI,6),('건강검진 묶음과 겹치면 두 번 안 셈',[['검사-건강검진-강아지-골드 할인',1],[L,1]],None,13)):
            r=await go(rows);check(n,(want is None or sorted(r[0])==sorted(want)) and r[1]==cnt,r)
        r=await go([['내복약-항경련제추가(4종류)',1],['검사-혈액(혈청)-Chemistry(항목당)',3],['검사-호르몬 시간4종',1]]);check('내복약 4종류·항목당·다른 4종은 간·신장으로 안 읽음',r[0]==[] and r[1]==3,r)
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
