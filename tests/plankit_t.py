# 🧫 인투벳 Plan → 검사 의뢰: 전염병 키트 줄 인식 (범백 키트가 CBC로, 파보장염 키트가 췌장염 키트로 잘못 맞던 것 · 고양이 트리플 · 글자 깨짐) (가짜 Firebase)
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
        return await route.fulfill(json=get(path))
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
