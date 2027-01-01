# 👁 인투벳 Plan → 검사 의뢰: 안압·눈물량(쉬르머/스키머)·형광염색(플로로신 등) 인식, 인공눈물 같은 약은 안 걸림 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/planeye_t.py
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
NAMES=["검사-안압검사","검사-눈물량 검사","검사-스키머 테스트","검사-쉬르머 눈물검사","검사-형광염색검사","검사-플로로신 염색","검사-플루오레세인","안압측정","쉬르머","인공눈물 점안액","검사-일역(털구)<BC","진찰비(~10kg)","검사-털압주정","검사-혈압측정","Schirmer tear test","STT","Tear production test","Fluorescein stain","Fluorescein staining","IOP","Tonometry","TonoVet IOP","Artificial tears eye drops","검사-Fluorescein"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1300,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        res=await pg.evaluate("""(N)=>N.map(n=>{const j={qx:500,rows:[{y:40,c:[{x:120,t:n},{x:500,t:'1'}]}]};const r=planParse(j);return [n,[...r.tests].join('|')]})""",NAMES)
        exp={"검사-안압검사":"안압","검사-눈물량 검사":"눈물량 검사","검사-스키머 테스트":"눈물량 검사","검사-쉬르머 눈물검사":"눈물량 검사","검사-형광염색검사":"형광 염색","검사-플로로신 염색":"형광 염색","검사-플루오레세인":"형광 염색","안압측정":"안압","쉬르머":"눈물량 검사","인공눈물 점안액":"","검사-일역(털구)<BC":"CBC","진찰비(~10kg)":"","검사-털압주정":"혈압","검사-혈압측정":"혈압","Schirmer tear test":"눈물량 검사","STT":"눈물량 검사","Tear production test":"눈물량 검사","Fluorescein stain":"형광 염색","Fluorescein staining":"형광 염색","IOP":"안압","Tonometry":"안압","TonoVet IOP":"안압","Artificial tears eye drops":"","검사-Fluorescein":"형광 염색"}
        for n,t in res: check('Plan 줄 "%s" → %s'%(n,exp[n] or '(없음)'),t==exp[n],t)
        tk=await pg.evaluate("[QTESTS['기타'].map(x=>x[0]).join(','),PLMAP.some(x=>x[0]==='눈물량 검사'),PLMAP.some(x=>x[0]==='형광 염색')]")
        check('검사 오더 목록에 눈물량·형광 염색 칸이 있음','눈물량 검사' in tk[0] and '형광 염색' in tk[0], tk)
        print('errors',errs);check('errors 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
