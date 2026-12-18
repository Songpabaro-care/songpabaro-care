# 결과지·수치 회차 기록·48시간 정리 테스트 (가짜 Firebase)
import json,re,asyncio,time,random,string,sys
from playwright.async_api import async_playwright
DB={};LOG=[];ARCH={'mode':'ok'}
def get(path):
    o=DB
    for k in [x for x in path.split('/') if x]:
        if not isinstance(o,dict) or k not in o: return None
        o=o[k]
    return o
def setp(path,v,patch=False):
    ks=[x for x in path.split('/') if x];o=DB
    for k in ks[:-1]: o=o.setdefault(k,{})
    if v is None: o.pop(ks[-1],None)
    elif patch:
        d=o.setdefault(ks[-1],{})
        for kk,vv in v.items():
            sub=[x for x in kk.split('/') if x];t=d
            for s in sub[:-1]: t=t.setdefault(s,{})
            if vv is None: t.pop(sub[-1],None)
            else: t[sub[-1]]=vv
    else: o[ks[-1]]=v
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    from urllib.parse import unquote
    path=unquote(m.group(1));LOG.append(r.method+' '+path)
    if path.startswith('/labx/') and ARCH['mode']=='deny':
        return await route.fulfill(status=401,json={"error":"Permission denied"})
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    body=r.post_data
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT' and ARCH['mode']=='ok':
        # 서버 PC 보관소 흉내: 이전 기록 3회 올림
        no=mm.group(1);t0=int(time.time()*1000)-40*24*3600*1000
        h={("NX700@%d"%(t0+i*7*24*3600*1000)):{"t":t0+i*7*24*3600*1000,"u":"FDC NX700","items":{"CRE-P":"%.1f mg/dl"%(1.2+i*0.3),"BUN-P":"%d mg/dl"%(25+i*5)}} for i in range(3)}
        setp('/labx/songpa-baro-care/'+no,{"t":t0,"n":3,"h":h})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)
H=3600*1000;D=24*H
async def main():
    now=int(time.time()*1000)
    mid=int(time.mktime(time.localtime(now/1000)[:3]+(0,0,0,0,0,-1)))*1000
    labt=max(now-2*3600*1000,(mid+now)//2) # 앱의 "오늘"은 자정부터라, 자정 직후엔 2시간 전이 어제로 빠짐
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "munjin":{"1765000000000_1234":{"no":"1234","t":now-60000,"name":"콩이","sp":"dog"}},
      "rooms":{"songpa-baro-care":{"config":{"lab":{"mode":"use"}},
        "labv":{"20231187":{"ISMART":{"t":labt,"u":"i-Smart300Vet","items":{"Na":"150 mmol/L","K":"2.8 mmol/L","Cl":"112 mmol/L","pH":"7.21","HCO3":"14.2 mmol/L"}}}},
        "care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"20231187","species":"dog","bw":"4.2","category":"입원","logs":[]},
                         "h2":{"id":"h2","name":"보리","chartNo":"55","species":"dog","bw":"3","category":"입원","logs":[]}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1920,'height':1080});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));FULL=[];pg.on('request',lambda r:('/munjin.json' in r.url and 'shallow' not in r.url) and FULL.append(r.url))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("S.room='care';render()");await pg.wait_for_timeout(300)
        check('no calc button for patient without LIS', await pg.evaluate("labCalcBtn(S.p.care.find(p=>p.id==='h2'))")=='')
        await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(400)
        check('calc button on card', await pg.evaluate("document.querySelectorAll('[data-act=labcalc]').length")==1)
        await pg.click('[data-act=labcalc]');await pg.wait_for_timeout(600)
        st=await pg.evaluate("[S.room,S.ck,S.cw.bw,S.cv.kc_k,S.cv.bc_h,S.cv.na_m]");print(st)
        check('opens calc with blood gas tool (pH present)', st[0]=='calc' and st[1]=='bgf')
        check('weight + LIS values filled', st[2]=='4.2' and st[3]=='2.8' and st[4]=='14.2' and st[5]=='150')
        txt=await pg.evaluate("document.body.innerText");check('K result shown', 'KCl' in txt and 'KCl 최대 속도' in txt)
        print('toast:',await pg.evaluate("document.getElementById('toast').textContent"))
        # 문진: 키가 같으면 전체를 다시 받지 않음
        await pg.evaluate("S.mjAll=null");n0=len(FULL)
        await pg.evaluate("mjFetch()");await pg.wait_for_timeout(300);await pg.evaluate("mjFetch()");await pg.wait_for_timeout(300)
        n1=len(FULL)
        check('munjin full fetched once for same keys', n1-n0==1)
        await pg.evaluate("MJKC.t=Date.now()-20*60000");await pg.evaluate("mjFetch()");await pg.wait_for_timeout(300)
        check('no refetch after 20 min if keys same (not on mj screen)', len(FULL)==n1)
        DB['munjin']['1765000000001_5678']={"no":"5678","t":now,"name":"두부","sp":"cat"}
        await pg.evaluate("mjFetch()");await pg.wait_for_timeout(300)
        check('refetch when new munjin', len(FULL)==n1+1)
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
