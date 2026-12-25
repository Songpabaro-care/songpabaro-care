# 📄 보호자 검진 안내문 2: 소견별 보호자 설명(KO_X)·신호등·등급 체크리스트·집에서 할 일·지난 검진과 달라진 소견·US 신장 길이 칸 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/ckx_t.py
import json,re,asyncio,time,random,string,base64
from playwright.async_api import async_playwright
DB={};REQ=[]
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
    path=unquote(m.group(1))
    if r.method=='GET':
        if r.headers.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        return await route.fulfill(status=200,headers={"Content-Type":"application/json"},body=json.dumps(get(path)))
    body=r.post_data
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT':
        no=mm.group(1);REQ.append(json.loads(body))
        # 지난 검진: 담낭 슬러지(계속)·신장 CMD 저하(이번엔 없음) · 오늘 새로: 심잡음·방광 슬러지
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2026-03-01":{"wt":7.0,"bcs":7,"crea":1.4,"fx":"gb=sludge (mobile)|kid@RT=CMD decreased|bcs=7/9"}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)

async def main():
    pe={"wt":"7.2","bcs":"7/9","mcs":"NRF","ment":"BAR","mm":"pink","crt":"<1.5sec","mur":"Grade II/VI","lung":"Clear","bp":"150",
        "crea":"1.4","bun":"28","sdma":"16","alt":"70","alp":"120","alb":"3.2","tp":"7.0","sg":"1.045","crys":"Struvite","hct":"38","wbc":"9",
        "calc":"2","ging":"1","gb":"sludge (mobile)","ub":"sediment","kidl_a":"43.1","kidl_b":"41.6","kid_a":"NRF","kid_b":"NRF","liver":"NRF",
        "vhs":"10.1","xcs":"NRF","xlp":"NRF","xliv":"NRF","xki":"NRF","xub":"NRF","t4":"2.1","na":"148","k":"4.1"}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"나비","chartNo":"0009001","species":"cat","breed":"KSH","sex":"M","neu":True,"birth":"2017-01-01","pe":pe,
         "soap":{"s":"","o":"","a":"Gallbladder sludge, Urinary bladder sediment (monitor), Overweight","p":"Increase water intake, Reduce feeding 10%, Recheck in 6 months"}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("ckPre=()=>{};setRoom('checkup')");await pg.wait_for_timeout(1500)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        # 1) 설명표 커버: 서식의 이상 보기 중 설명 없는 것 세기 (정보용) + 3단계 소견에 집에서 할 일 없음
        cov=await pg.evaluate("""(()=>{let n=0,miss=[];OSC.forEach(c=>c.r.forEach(r=>{if(!r.o||!Array.isArray(r.o))return;r.o.forEach(v=>{const z=zOf(c,r.k);if(z!==undefined&&nrfEq(v,z))return;if(["NRF","normal","none","No murmur","-","+","0","0/5","stable","pink","BAR","<1.5sec","not palpable","strong & synchronous","Clear","not visualized (spayed)","neutered","not performed","adequate","RL","LL","VD","DV"].includes(v))return;n++;if(!koX(r.k,v))miss.push(c.t+':'+r.k+'='+v)})}));return {n,miss}})()""")
        print('abnormal options',cov['n'],'without explanation',len(cov['miss']),cov['miss'][:40])
        check('explanation covers most abnormal options', len(cov['miss'])<=cov['n']*0.33)
        bad=await pg.evaluate("Object.entries(KO_X).filter(([k,v])=>!(Array.isArray(v)&&v.length===4&&typeof v[0]==='string'&&[1,2,3].includes(v[1]))).map(x=>x[0])")
        check('KO_X rows well-formed', bad==[])
        # 2) fx 목록
        fx=await pg.evaluate("ckFindings(find('checkup','c1')).fx.map(x=>x.k+(x.side?'@'+x.side:'')+'='+x.v)");print('fx',fx)
        check('fx has murmur, gb sludge, ub sediment, bcs, crystal', all(x in fx for x in ['mur=Grade II/VI','gb=sludge (mobile)','ub=sediment','bcs=7/9','crys=Struvite']))
        sm=await pg.evaluate("ckSum(find('checkup','c1'))");print('sum fx',sm.get('fx'),'kidl',sm.get('kidl_a'))
        check('ckSum carries fx + kidney length', 'gb=sludge (mobile)' in (sm.get('fx') or '') and sm.get('kidl_a')==43.1)
        # 3) US 탭에 신장 길이 칸
        await pg.evaluate("S.oCat='US';render()");await pg.wait_for_timeout(600)
        html=await pg.evaluate("document.body.innerText")
        check('US tab shows kidney length (mm) field', '신장 길이' in html and '43.1' in html)
        # 4) 안내문: 등급 칩 → 프리미엄 · 신호등 · 섹션
        await pg.evaluate("ckRepOpen('c1')");await pg.wait_for_timeout(6000)
        check('pkg chips in sheet', await pg.evaluate("document.querySelectorAll('[data-act=ckpkg]').length===3"))
        await pg.evaluate("[...document.querySelectorAll('[data-act=ckpkg]')].find(b=>b.dataset.v==='pr').click()");await pg.wait_for_timeout(1200)
        check('pkg saved', await pg.evaluate("find('checkup','c1').pkg==='pr'"))
        parts=await pg.evaluate("ckPkgParts(find('checkup','c1')).map(x=>x.n+(x.ok?'✓':'○'))");print('parts',parts)
        check('parts: chem/us/ua/bp/t4 ok, eye/ear missing', all(x in parts for x in ['혈청 화학✓','복부 초음파✓','소변 검사✓','혈압✓','갑상선 (T4)✓','눈○','귀○']))
        sev=await pg.evaluate("ckSev(ckFindings(find('checkup','c1')))");print('sev',sev)
        check('severity = 2 (확인 필요)', sev==2)
        h=await pg.evaluate("S.ckr.c.height");print('height',h);check('canvas tall', h>2500)
        du=await pg.evaluate("S.ckr.c.toDataURL('image/png')");open('/tmp/ckx.png','wb').write(base64.b64decode(du.split(',')[1]))
        st=await pg.evaluate("(document.getElementById('ckrSt')||{}).textContent");print('status',st)
        # 지난 검진 fx 비교: 서버 흉내가 fx를 돌려줌
        hist=await pg.evaluate("S.ckHist['9001']");print('hist',hist)
        check('hist fx loaded', bool(hist) and 'fx' in (hist.get('2026-03-01') or {}))
        # 3단계 소견: 수의사 직접 설명 칸이 생기고 자동 설명은 안 들어감
        await pg.evaluate("(()=>{const p=find('checkup','c1');p.pe.liver='mass';save('checkup')})()");await pg.wait_for_timeout(300)
        await pg.evaluate("ckRepOpen('c1')");await pg.wait_for_timeout(1500)
        check('vet-only box for severity 3', await pg.evaluate("!!document.querySelector('[data-ckt^=\"xv|\"]')"))
        sev3=await pg.evaluate("ckSev(ckFindings(find('checkup','c1')))");check('severity 3 with liver mass', sev3==3)
        du=await pg.evaluate("S.ckr.c.toDataURL('image/png')");open('/tmp/ckx3.png','wb').write(base64.b64decode(du.split(',')[1]))
        # 집에서 할 일: 겹치지 않게
        home=await pg.evaluate("(()=>{const fd=ckFindings(find('checkup','c1')),h=[];fd.fx.forEach(x=>{const e=koX(x.k,x.v);if(e&&e[2]&&!h.includes(e[2]))h.push(e[2])});return h})()");print('home',home)
        check('home-care list from findings', len(home)>=2 and len(set(home))==len(home))
        # 📑 A4 쪽 나누기 + PDF
        await pg.evaluate("ckRepOpen('c1')");await pg.wait_for_timeout(1500)
        info=await pg.evaluate("(()=>{const p=find('checkup','c1'),c=S.ckr.c;const P=ckRepPages(p,c);return {n:P.length,h:P.map(x=>x.height),w:P[0].width,cuts:(c.cuts||[]).length,src:c.height}})()")
        print('pages',info)
        check('A4 pages: ratio 1.414, cover whole image', info['n']>=3 and info['h'][0]==round(1080*1.414) and info['cuts']>5)
        pdfb=await pg.evaluate("(async()=>{const p=find('checkup','c1');const P=ckRepPages(p,S.ckr.c);const b=await ckRepPdf(p,P);const a=await b.arrayBuffer();return Array.from(new Uint8Array(a).slice(0,8)).map(x=>String.fromCharCode(x)).join('')+'|'+b.size})()")
        print('pdf head',pdfb)
        check('pdf blob starts with %PDF and is big', pdfb.startswith('%PDF-1.4') and int(pdfb.split('|')[1])>100000)
        pdfall=await pg.evaluate("(async()=>{const p=find('checkup','c1');const P=ckRepPages(p,S.ckr.c);const b=await ckRepPdf(p,P);const a=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<a.length;i++)s+=String.fromCharCode(a[i]);return btoa(s)})()")
        open('/tmp/ckx.pdf','wb').write(base64.b64decode(pdfall))
        pg1=await pg.evaluate("(()=>{const p=find('checkup','c1');return ckRepPages(p,S.ckr.c)[0].toDataURL('image/png')})()");open('/tmp/ckx_p1.png','wb').write(base64.b64decode(pg1.split(',')[1]))
        bk=await pg.evaluate("(()=>{const p=find('checkup','c1'),c=S.ckr.c,W=c.width,PH=Math.round(W*1.414);const n=ckRepPages(p,c).length;return {brk:c.brk,n}})()");print('brk',bk)
        check('appendix starts on its own page (forced break)', len(bk['brk'])==1 and bk['n']>=4)
        check('buttons', await pg.evaluate("!!document.querySelector('[data-act=ckrpdf]')&&!!document.querySelector('[data-act=ckrpages]')"))
        print('errors',errs)
        await b.close()
    print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
