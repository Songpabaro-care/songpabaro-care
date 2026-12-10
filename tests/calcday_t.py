# 계산 탭: 환축 고르면 오늘 검사 수치만 자동 입력 (가짜 Firebase)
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
    import datetime
    now=int(time.time()*1000)
    d0=int(datetime.datetime.combine(datetime.date.today(),datetime.time()).timestamp()*1000)  # 오늘 자정(로컬)
    tod=max(d0+60000,now-2*H);yday=d0-3*H
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"config":{"lab":{"mode":"use"}},
        "labv":{"101":{"ISMART":{"t":tod,"u":"i-Smart300Vet","items":{"Na":"150 mmol/L","K":"2.8 mmol/L","pH":"7.21","HCO3":"14.2 mmol/L","Glu":"300 mg/dL"}},
                       "ISMART@%d"%yday:{"t":yday,"u":"i-Smart300Vet","items":{"K":"4.1 mmol/L","Na":"140 mmol/L"}},
                       "BC5000":{"t":tod-60000,"u":"BC-5000","items":{"HCT":"18.5 %"}}},
                "202":{"ISMART":{"t":yday,"u":"i-Smart300Vet","items":{"K":"3.0 mmol/L","HCO3":"12 mmol/L","Glu":"80 mg/dL","HCT":"20 %"}}}},
        "care_patients":{
          "h1":{"id":"h1","name":"초코","chartNo":"101","species":"dog","bw":"4.2","category":"입원","logs":[],
                "tasks":[{"id":"t1","name":"혈당 측정","h":[{"due":tod,"t":min(now-1000,tod+30*60000),"by":"간호","lid":"lx1","v":{"bg":"260"}},{"due":yday,"t":yday,"by":"간호","lid":"lx0","v":{"bg":"500"}}]}]},
          "h2":{"id":"h2","name":"보리","chartNo":"202","species":"cat","bw":"3","category":"입원","logs":[],
                "tasks":[{"id":"t2","name":"혈당 측정","h":[{"due":yday,"t":yday,"by":"간호","lid":"ly","v":{"bg":"99"}}]}]}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('calc')");await pg.wait_for_timeout(300)
        await pg.select_option('select[data-cw=pid]','h1');await pg.wait_for_timeout(400)
        cv=await pg.evaluate("[S.cw.bw,S.cv.kc_k,S.cv.na_m,S.cv.bc_h,S.cv.bg_ph,S.cv.bg_glu,S.cv.in_bg,S.cv.tx_cu,S.cv.tr_c]");print(cv)
        check('체중 자동', cv[0]=='4.2')
        check('오늘 최신 K·Na·HCO3·pH (어제 값 아님)', cv[1:5]==['2.8','150','14.2','7.21'])
        check('혈당은 LIS보다 늦게 잰 오늘 바이탈 260 (어제 500 아님)', cv[5]=='260' and cv[6]=='260')
        check('HCT → 현재 PCV 두 수혈 계산기', cv[7]=='18.5' and cv[8]=='18.5')
        txt=await pg.evaluate("document.querySelector('.cplis')&&document.querySelector('.cplis').textContent||''");print(txt)
        check('오늘 검사 자동 입력 안내', '오늘 검사' in txt and 'K 2.8' in txt)
        check('계산 전 확인 문구', (await pg.evaluate("(document.querySelector('.cpchk')||{}).textContent||''")).startswith('⚠ 계산 전에'))
        await pg.evaluate("S.ck='ins';render()");await pg.wait_for_timeout(200)
        check('인슐린 계산기 혈당 칸 채워짐', await pg.evaluate("document.querySelector('[data-cin=in_bg]').value")=='260')
        await pg.select_option('select[data-cw=pid]','h2');await pg.wait_for_timeout(400)
        cv2=await pg.evaluate("[S.cw.bw,S.cv.kc_k,S.cv.bc_h,S.cv.bg_glu,S.cv.in_bg,S.cv.tx_cu,S.cwLis]");print(cv2)
        check('어제 기록만 있는 환축: 수치 안 넣고 앞 환축 값도 지움', cv2[0]=='3' and all(v is None for v in cv2[1:]))
        check('수치 안 넣었으면 확인 문구 없음', await pg.evaluate("!document.querySelector('.cpchk')"))
        check('어제 기록뿐이면 교정 계산 버튼 없음', await pg.evaluate("labCalcBtn(S.p.care.find(p=>p.id==='h2'))")=='')
        check('오늘 기록 있으면 교정 계산 버튼', await pg.evaluate("labCalcBtn(S.p.care.find(p=>p.id==='h1'))")!='')
        await pg.select_option('select[data-cw=pid]','');await pg.wait_for_timeout(300)
        await pg.evaluate("S.cv.kc_k='3.3'");await pg.select_option('select[data-cw=pid]','h1');await pg.wait_for_timeout(300)
        check('직접 입력 뒤 환축 고르면 오늘 값으로', await pg.evaluate("S.cv.kc_k")=='2.8')
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
