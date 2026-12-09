# ⏰ 칸 보기 열린 칸 바로 아래 + 관리 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
import json,re,asyncio,time,random,string,sys
from playwright.async_api import async_playwright
DB={};LOG=[];ARCH={'mode':'ok'};REQ=[];BADK=[]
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
    def badk(o):
        if isinstance(o,dict):
            return any((k!='.sv' and re.search(r'[.$#\[\]/]',k)) or badk(v) for k,v in o.items())
        if isinstance(o,list): return any(badk(v) for v in o)
        return False
    if r.method in ('PUT','PATCH','POST') and body:
        try: jb=json.loads(body)
        except Exception: jb=None
        if r.method=='PATCH' and isinstance(jb,dict): jb={k.replace('/','_'):v for k,v in jb.items()}
        if badk(jb): BADK.append(path);return await route.fulfill(status=400,json={"error":"Invalid key"})
    mm=re.match(r'/rooms/songpa-baro-care/labreq/(\w+)$',path)
    if mm and r.method=='PUT' and ARCH['mode']=='ok':
        no=mm.group(1);REQ.append(json.loads(body))
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2025-06-10":{"wt":5.1,"bcs":6,"crea":1.1,"sdma":12,"bun":20,"alt":60},"2026-01-05":{"wt":5.4,"bcs":7,"crea":1.3,"sdma":15,"bun":24,"alt":95}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)


async def main():
    now=int(time.time()*1000);H=3600000
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치 태블릿","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{
        "h1":{"id":"h1","name":"초코","chartNo":"77","species":"dog","category":"입원","logs":[],"tasks":[{"id":"t1","name":"세파졸린 22 mg/kg IV","due":now+1*H,"every":12},{"id":"t2","name":"HR 측정","due":now+30*60000,"every":4}]},
        "h2":{"id":"h2","name":"보리","chartNo":"78","species":"cat","category":"입원","logs":[],"tasks":[{"id":"t3","name":"마로피턴트 1 mg/kg SC","due":now+2*H,"every":24}],"feed":[]}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1100,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("qls('txgrid','1');scrOpen('tx')");await pg.wait_for_timeout(800)
        cells=await pg.query_selector_all('td[data-act=txgsel][data-id=h1][data-k=d]')
        check('grid cells', len(cells)>3)
        await cells[len(cells)//2+1].click();await pg.wait_for_timeout(500)
        check('관리 버튼은 접혀 있음', await pg.evaluate("!document.querySelector('.txgpr .txgmg') && !!document.querySelector('.txgpr [data-act=txgmgt]')"))
        await pg.evaluate("document.querySelector('.txgpr [data-act=txgmgt]').click()");await pg.wait_for_timeout(300)
        r=await pg.evaluate("""(()=>{const pr=document.querySelector('.txgpr');if(!pr)return null;const prev=pr.previousElementSibling;const rows=[...document.querySelectorAll('.txg tr')];return {after:prev&&prev.querySelector('[data-id=h1]')?1:0,idx:rows.indexOf(pr),tot:rows.length,mg:!!pr.querySelector('.txgmg'),items:[...pr.querySelectorAll('.txgt .txgtn')].map(e=>e.textContent)}})()""")
        print(r);check('pane right under the patient', r and r['after']==1 and r['idx']<r['tot']-1)
        check('drug list in pane', r and any('세파졸린' in x for x in r['items']) and not any('HR' in x for x in r['items']))
        await pg.screenshot(path='/tmp/txg.png')
        await pg.evaluate('''document.querySelector(".txgpr [data-act=txgev][data-t=t1][data-v=\\"8\\"]").click()''');await pg.wait_for_timeout(2500)
        t1=[t for t in get('/rooms/songpa-baro-care/care_patients/h1')['tasks'] if t['id']=='t1'][0]
        lg=get('/rooms/songpa-baro-care/care_patients/h1')['logs']
        print('t1',t1.get('every'),[l.get('text') for l in lg][:3]);check('every changed + logged', t1['every']==8 and any('간격' in (l.get('text') or '') for l in lg))
        await pg.evaluate('''document.querySelector(".txgpr [data-act=txgdl][data-t=t1]").click()''');await pg.wait_for_timeout(300)
        check('first delete tap arms', await pg.evaluate("document.querySelector('.txgpr [data-act=txgdl][data-t=t1]').textContent")=='한 번 더')
        await pg.evaluate('''document.querySelector(".txgpr [data-act=txgdl][data-t=t1]").click()''');await pg.wait_for_timeout(500)
        check('deleted', not any(t['id']=='t1' for t in get('/rooms/songpa-baro-care/care_patients/h1')['tasks']))
        mc=await pg.query_selector_all('td[data-act=txgsel][data-id=h1][data-k=m]');await mc[len(mc)//2].click();await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('.txgpr [data-act=txgmgt]').click()");await pg.wait_for_timeout(300)
        it=await pg.evaluate("[...document.querySelectorAll('.txgpr .txgtn')].map(e=>e.textContent)");print(it)
        check('measure pane lists HR', any('HR' in x for x in it))
        await pg.evaluate('''document.querySelector(".txgpr [data-act=txged][data-t=t2]").click()''');await pg.wait_for_timeout(600)
        check('edit opens task editor', await pg.evaluate("!!document.querySelector('[data-tke=\"t2\"]')"))
        await pg.evaluate("document.getElementById('tk').classList.remove('open')");await pg.wait_for_timeout(200)
        await pg.evaluate('''document.querySelector(".txgpr [data-act=tkat][data-v=jAdd]").click()''');await pg.wait_for_timeout(900)
        r=await pg.evaluate("(()=>{const e=document.getElementById('jAdd');if(!e)return null;const b=e.getBoundingClientRect();return [document.getElementById('tk').classList.contains('open'),S.tkTab,Math.round(b.top),innerHeight]})()");print('jAdd',r)
        check('➕ 바이탈·관찰·간호 opens add section in view', r and r[0] and r[1]=='plan' and 0<=r[2]<r[3])
        # 고른 처치 고치기
        await pg.evaluate("(()=>{const p=find('care','h1');cartOf(p).push({key:'t:수액 확인',name:'수액 확인',every:2,at:0,kind:'t'});S.cartOpen=true;tkRender()})()");await pg.wait_for_timeout(300)
        await pg.evaluate("document.querySelector('[data-act=carted][data-i=\"0\"]').click()");await pg.wait_for_timeout(300)
        check('cart edit panel', await pg.evaluate("!!document.querySelector('.carte')"))
        await pg.evaluate("document.querySelector('.carte [data-act=cartev][data-v=\"6\"]').click()");await pg.wait_for_timeout(200)
        await pg.evaluate("(()=>{const i=document.querySelector('.carte [data-cart=at]');i.value='22:30';i.dispatchEvent(new Event('change',{bubbles:true}))})()");await pg.wait_for_timeout(200)
        await pg.evaluate("(()=>{const i=document.querySelector('.carte [data-cart=n]');i.value='수액 라인 확인';i.dispatchEvent(new Event('change',{bubbles:true}))})()");await pg.wait_for_timeout(200)
        it=await pg.evaluate("(()=>{const x=cartOf(find('care','h1'))[0];const d=new Date(x.at);return [x.every,d.getHours(),d.getMinutes(),x.name]})()");print('cart',it)
        check('cart item edited (6h, 22:30, name)', it==[6,22,30,'수액 라인 확인'])
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
