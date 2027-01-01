# 🧫 인투벳 Plan → 검사 의뢰: 전염병 키트 줄 인식 (범백 키트가 CBC로, 파보장염 키트가 췌장염 키트로 잘못 맞던 것 · 고양이 트리플 · 글자 깨짐) · SDMA 줄이 깨져 읽혀도 인식 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/plankit_t.py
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
# (Plan 줄, 맞춰야 할 칸) · 맨 앞 두 줄은 12/26 병원에서 실제로 못 맞춘 글자 그대로
KIT=[("검사-키트-FPV Ag(항원),범벽털구감소증검사","범백"),("검사-키트-FeL\\/ Ag+FlV Ab+Hw Ag,고양이트리플","고양이 트리플"),
 ("검사-키트-FPV Ag(항원),범백혈구감소증검사","범백"),("검사-키트-FP\\/ Ag(항원)","범백"),("검사-키트-범백","범백"),("검사-키트-FeLV Ag+FIV Ab+Hw Ag,고양이트리플","고양이 트리플"),("검사-키트-FeLV Ag+F1V Ab+HVV Ag,고앙이트리블","고양이 트리플"),("검사-키트-FeIV Ag+F|V Ab+Hw Ag","고양이 트리플"),("검사-키트-고양이트리플","고양이 트리플"),
 ("검사-키트-FeLV Ag+FIV Ab,고양이백혈병","FeLV/FIV"),("검사-키트-FeL\\/ Ag","FeLV/FIV"),("검사-키트-CPV Ag,파보장염검사","파보"),("검사-키트-CP\\/ Ag(항원),파보장염검사","파보"),("검사-키트-CCV Ag,코로나장염검사","코로나"),("검사-키트-CPV Ag+CCV Ag,파보코로나","파보·코로나"),("검사-키트-CDV Ag(항원),홍역검사","디스템퍼"),
 ("검사-키트-HW Ag,심장사상충검사","심장사상충"),("검사-키트-FHW Ag,고양이심장사상충","고양이 심장사상충"),("검사-키트-4Dx,심장사상충+라임+에를리키아+아나플라즈마","4Dx"),("검사-키트-Giardia Ag,지알디아","지아디아"),("검사-키트-CIV Ag,인플루엔자","인플루엔자"),("검사-키트-FCoV Ab(항체),고양이코로나","FCoV"),("검사-Parvovirus Ag 키트","파보")]
# 딱 맞는 칸이 없는 키트는 일부만 고르지 않고 '못 맞춤'으로 (검사실이 다른 키트로 알아듣지 않게)
NONE=["검사-키트-CPV Ag+CCV Ag+Giardia Ag,강아지트리플","검사-키트-HW Ag+에를리키아+라임","검사-키트-항체가(파보,홍역)","검사-키트-항체가 파보","검사-키트-톡소플라즈마","검사-키트-트리플","검사-PCR-범백혈구감소증"]
# 키트 규칙이 생겨도 그대로여야 하는 줄
KEEP=[("검사-키트-cPL,췌장염검사","췌장염 키트"),("검사-키트-fPL","췌장염 키트"),("검사-키트-SDMA","SDMA"),("검사-키트-NT-proBNP","proBNP"),("검사-키트-SAA","SAA"),("검사-일역(털구)<BC","CBC"),("검사-CBC(혈구)","CBC"),("검사-혈구검사","CBC"),("검사-전해질","전해질"),("검사-요검사 스틱","요스틱"),("검사-혈당 스트립","GLU"),("검사-혈압측정","혈압"),("검사-흉부 방사선","흉부 방사선")]
# SDMA: 인투벳 이름은 "검사-혈액-SDMA", 병원 PC에서 실제로 읽힌 글자는 "검사-일역-SDivIA"(둘 다 12/26 사진). 나머지는 다른 줄에서 본 틀리는 방식(V→\\/ · -C→< · 띄어 읽기 · 숫자로 읽기)으로 만든 것
SDMA=["검사-일역-SDivIA","검사-일역-SD iv IA","검사-혈액-SDMA","검사-일역-SDMA","검사-털액-SDMA","검사-일역-SDIVIA","검사-일역-SDlVlA","검사-일역-SDM스","검사-일역-SD\\/IA","검사-일역-SDI\\/IA","검사-일역-SD|\\/|A","검사-일역-5DMA","검사-일역-50MA","검사-일역-SOMA","검사-일역-S0MA","검사-일역-S DMA","검사-일역-S D M A","검사-일역-SDNA","검사-일역<DMA","검사-일역.SDMA","검사-일역-SDMÄ","검사-일역-SDhqA","검사-일역-SDM4","검사-일역-SD에A","검사-일역-SD뻐","검사-일역-SDM시","검사-일역-SDM","검사-일역-DMA","검사-일역SDMA","검사-일 역-SDMA","검사-혈당-SDMA","검시-혈액-SDMA","검사-키트-SDMA","검사-Chemistry(SDMA)"]
NOSD=["검사-혈액-SAA","검사-혈액-DNA검사","검사-혈액-SNAP","검사-혈액-DAT","검사-혈액-ANA","검사-혈액-Spec cPL","검사-혈액-CRP","검사-혈액-D-dimer","검사-혈액-DIC","검사-혈액-TDM","검사-혈액-DEA(혈액형)","검사-혈액-SO2","검사-혈액-50% 할인","검사-혈액-5종","검사-혈액-50회","검사-혈액-LDH","검사-방사선 50mA","검사-초음파-간이(단일장기)","수액-5DW Add","주사-Sonata","soma 5D","검사-혈액(혈청)-Chemistry(항목당)"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1300,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        one=lambda ns,sp=None:pg.evaluate("([N,sp])=>N.map(n=>{const r=planParse({qx:500,rows:[{y:40,c:[{x:120,t:n},{x:500,t:'1'}]}]},sp?{species:sp}:null);return [n,[...r.tests].join('|'),r.raw.map(x=>x[0]).join('|')]})",[ns,sp])
        for (n,t,l),(_,w) in zip(await one([x[0] for x in KIT]),KIT): check('키트 줄 "%s" → %s'%(n,w),t==w and l==w,(t,l))
        for n,t,l in await one(NONE): check('딱 맞는 칸이 없으면 못 맞춤 "%s"'%n,t=='' and l=='',(t,l))
        for (n,t,l),(_,w) in zip(await one([x[0] for x in KEEP]),KEEP): check('그대로 "%s" → %s'%(n,w),t==w,(t,l))
        x=await one(["검사-키트-HW Ag,심장사상충검사","검사-키트-트리플"],'cat');check('고양이 환축이면 고양이 심장사상충 · 고양이 트리플',[y[1] for y in x]==['고양이 심장사상충','고양이 트리플'],x)
        x=await one(["검사-키트-HW Ag,심장사상충검사","검사-키트-트리플"],'dog');check('강아지 환축이면 심장사상충 · 트리플은 고르지 않음',[y[1] for y in x]==['심장사상충',''],x)
        x=[(n,t,l) for n,t,l in await one(SDMA) if t!='SDMA' or l!='SDMA'];check('SDMA 줄이 깨져 읽혀도 SDMA로 (%d가지)'%len(SDMA),x==[],x)
        x=[(n,t,l) for n,t,l in await one(NOSD) if 'SDMA' in t or 'SDMA' in l];check('다른 검사·약은 SDMA로 읽지 않음 (%d가지)'%len(NOSD),x==[],x)
        x=await pg.evaluate("()=>{const R=planParse({qx:500,rows:[{y:40,c:[{x:90,t:'검사-일역-'},{x:180,t:'SDMA'},{x:330,t:'회'},{x:500,t:'1'},{x:600,t:'0'}]},{y:60,c:[{x:120,t:'검사-일역-'},{x:500,t:'1'},{x:900,t:'SDMA'}]}]},null);return [[...R.tests],R.raw.map(x=>x[0])]}")
        check('이름이 두 칸으로 나뉘어 읽혀도 SDMA · 수량 칸 오른쪽 글자는 안 봄',x==[['SDMA'],['SDMA','']],x)
        # 12/26 병원 화면에서 실제로 읽힌 글자 그대로: 진찰비 · 혈청화학(항목당) 2개 · SDMA · 간이 초음파
        await pg.evaluate("""N=>{S.planWait=Date.now();planHandle('SBPLAN:'+JSON.stringify({v:2,t:Date.now(),qx:500,pet:'두부',nums:['7001'],rows:N.map((n,i)=>({y:40+i*20,c:[{x:120,t:n},{x:330,t:'회'},{x:500,t:i==1?'2':'1'}]}))}))}""",["진찰비(~10kg)","검사-털 역(털 Z)-Chemistry(@*?)","검사-일역-SDivIA","검사-초음파-간이(단일장기)"]);await pg.wait_for_timeout(400)
        x=await pg.evaluate("[[...Q.sel],Q.chemN,[...document.querySelectorAll('.chip.qtc.qsel')].map(b=>b.dataset.v),document.querySelector('.qplr').textContent]")
        check('화면의 Plan 그대로 → 오더 창에 SDMA가 골라짐 · 혈청화학 2개 · 뭐라고 읽었는지도 보임',x[0]==['SDMA'] and x[1]==2 and x[2]==['SDMA'] and 'SDMA ← 검사-일역-SDivIA' in x[3] and '못 맞춘' not in x[3],x)
        await pg.evaluate("document.querySelector('#qom').classList.remove('open')")
        x=await pg.evaluate("K=>{const have=new Set(Object.values(QTESTS).flat().map(x=>x[0]));return K.filter(k=>!have.has(k))}",sorted({w for _,w in KIT})+[ '고양이 심장사상충']);check('맞춘 이름이 모두 고르는 목록에 있음',x==[],x)
        # 끝까지: Plan 읽기 → 오더 창 → 보내기
        await pg.evaluate("""N=>{S.planWait=Date.now();planHandle('SBPLAN:'+JSON.stringify({v:2,t:Date.now(),qx:500,pet:'나비',nums:['8985'],rows:N.map((n,i)=>({y:40+i*20,c:[{x:120,t:n},{x:500,t:'1'}]}))}))}""",[KIT[0][0],KIT[1][0]]);await pg.wait_for_timeout(500)
        sel=await pg.evaluate("[...Q.sel]");tx=await pg.evaluate("document.querySelector('.qplr').textContent");on=await pg.evaluate("[...document.querySelectorAll('.chip.qtc.qsel')].map(b=>b.dataset.v)")
        check('오더 창에 두 키트만 골라져 있음(CBC 없음)',sorted(sel)==['고양이 트리플','범백'] and sorted(on)==['고양이 트리플','범백'],(sel,on))
        check('읽은 줄 안내에 못 맞춘 줄이 없음','못 맞춤' not in tx and '못 맞춘' not in tx and '범백 ←' in tx and '고양이 트리플 ←' in tx,tx)
        await pg.click('[data-act=qosend]');await pg.wait_for_timeout(1200)
        o=list((get('/rooms/songpa-baro-care/orders') or {}).values());check('검사실로 간 오더: 두 키트 · 혈구 기계 결과로 저절로 끝나지 않음',len(o)==1 and sorted(o[0]['tests'])==['고양이 트리플','범백'] and not o[0].get('an'),o)
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
