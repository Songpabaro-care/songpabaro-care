# 📅 어제와 비교(핵심 펼침·바뀐 것·[변화] 줄) · 📈 그래프(안압·슬개골·체중…) (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/compare_t.py [--shots]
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
SHOTS='--shots' in sys.argv
import datetime
def ds(n): return (datetime.date.today()-datetime.timedelta(days=n)).isoformat()
async def main():
    H={ds(20):{"iop_a":"32","iop_b":"18","mpl_a":"G3","mpl_b":"G1","wt":"5.1"},ds(10):{"iop_a":"24","iop_b":"17","mpl_a":"G2","wt":"5.2"},
       ds(1):{"bt":"38.5","hr":"120","mm":"pink","knuck_a":"0","knuck_b":"0","iop_a":"20","iop_b":"17","mpl_a":"G2","mpl_b":"G1","wt":"5.3"}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"진료실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0077","species":"dog","bw":"3.4","category":"입원","logs":[],
            "pe":{"bt":"39.4","hr":"120","mm":"pink","knuck_a":"1","knuck_b":"0","iop_a":"18","iop_b":"17","mpl_a":"G1","mpl_b":"G1","wt":"5.4"},"peH":H}},
        "checkup_patients":{"c9":{"id":"c9","name":"보리","chartNo":"55","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{"iop_a":"18","iop_b":"17"},"peH":H}}}}})
    ok=True
    def check(n,c,info=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':900,'height':1000},permissions=['clipboard-read','clipboard-write']);pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.add_init_script("try{localStorage.setItem('ckCats','[\"PE\",\"Neuro\",\"Eye\",\"Ortho\"]')}catch(e){}")
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("S.sel.checkup=null;S.ckMode=true;S.ckPid='h1';render()");await pg.wait_for_timeout(400)
        bar=await pg.evaluate("(document.querySelector('.chgbar')||{}).textContent||''")
        check('change bar counts 3 (옛 Knuckling 기록은 앞·뒷다리 둘 다로 옮겨짐)', '오늘 바뀐 것 3개' in bar and '38.5→39.4' in bar, bar)
        check('changed rows highlighted', await pg.evaluate("document.querySelectorAll('.cmpr.chg').length")==3)
        check('same rows say 같음', await pg.evaluate("document.querySelectorAll('.cmps').length")>=2)
        check('rest folded', await pg.evaluate("[...document.querySelectorAll('.cmpd summary')].some(s=>/나머지 항목 \\d+개/.test(s.textContent))"))
        t=await pg.evaluate("ckText(ckCur())")
        check('copy has [변화] line first', t.startswith('[변화]') and '39.4' in t.split('\n')[0], t[:160])
        await pg.click('[data-act=gro][data-c=Eye]');await pg.wait_for_timeout(400)
        check('IOP graph drawn', await pg.evaluate("!!document.querySelector('.grw svg path')"))
        gl=await pg.evaluate("(document.querySelector('.grw .grl')||{}).textContent||''")
        check('IOP summary line', 'OS 32→18' in gl, gl)
        await pg.click('[data-act=gro][data-c=Ortho]');await pg.wait_for_timeout(300)
        gl2=await pg.evaluate("[...document.querySelectorAll('.grw .grl')].map(x=>x.textContent).join('|')")
        check('patella grade summary', 'LT III→I' in gl2, gl2)
        if SHOTS:
            await pg.evaluate("document.querySelector('.chgbar').scrollIntoView();window.scrollBy(0,-120)");await pg.screenshot(path='/tmp/cmp_quick.png')
            await pg.evaluate("document.querySelector('.grw').scrollIntoView();window.scrollBy(0,-60)");await pg.screenshot(path='/tmp/cmp_graph.png')
        await pg.evaluate("document.querySelector('[data-act=grcp][data-g=iop]').click()");await pg.wait_for_timeout(300)
        clip=await pg.evaluate("navigator.clipboard.readText()")
        check('graph line copied', '초코' in clip and 'IOP' in clip, clip)
        await pg.evaluate("(()=>{const p=find('checkup','h1');p.pe.hr='140';save('checkup')})()");await pg.wait_for_timeout(500)
        snap=await pg.evaluate("find('checkup','h1').peH[todayStr()]")
        check('today snapshot saved', snap and snap.get('hr')=='140' and snap.get('iop_a')=='18', snap)
        srv=get('/rooms/songpa-baro-care/care_patients/h1/peH')
        check('snapshot reaches server', srv and ds(0) in srv, list((srv or {}).keys()))
        sm=await pg.evaluate("ckSum(find('checkup','h1'))")
        check('ckSum keeps iop/mpl', sm.get('iop_a')==18 and sm.get('mpl_a')==1, sm)
        # full card graph
        await pg.evaluate("S.ckMode=false;S.sel.checkup='c9';S.oCat='Eye';render()");await pg.wait_for_timeout(400)
        await pg.click('[data-act=gro][data-c=Eye][data-id=c9]');await pg.wait_for_timeout(400)
        check('full card graph opens', await pg.evaluate("!!document.querySelector('.grw svg')"))
        # patient w/o history: no compare
        check('no prev -> plain rows', await pg.evaluate("ckRows({id:'x',pe:{}},OSC.find(c=>c.t==='PE')).indexOf('cmpr')<0"))
        await ctx.close()
        check('no page errors',not errs,errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
