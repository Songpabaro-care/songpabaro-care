# ⌨ 바이탈 숫자판 · PNG 데이터 내장 · 서버 PC 보관(ckq) · 지난 검진 비교 테스트 (가짜 Firebase)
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
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"롱롱","chartNo":"1207","species":"dog","bw":"5.83","category":"입원","logs":[],"tasks":[{"id":"t1","name":"심박수·호흡수·혈압 측정","due":now-10*60000,"every":4},{"id":"t2","name":"바이탈 측정","due":now-10*60000,"every":4}]}},
        "checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"77","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':1280,'height':800})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("(()=>{const p=find('care','h1');vitOpen(p,p.tasks[0])})()");await pg.wait_for_timeout(500)
        r=await pg.evaluate("[S.vt&&S.vt.ks,document.querySelectorAll('#vtS .kp button').length,S.vt&&S.vt.kf]");print(r)
        check('keypad shown with 12 keys', r[1]==12 and r[2]=='hr')
        clk=lambda sel:pg.evaluate(f"document.querySelector('{sel}').click()")
        for kk in ['1','2','0']: await clk(f'#vtS [data-act=kpd][data-v="{kk}"]')
        check('enter label says 다음', '다음' in await pg.evaluate("document.querySelector('#vtS [data-act=kpent]').textContent"))
        check('tap counter closed by default (one link)', await pg.evaluate("document.querySelectorAll('#vtS [data-act=vtap]').length")==1 and not await pg.evaluate("!!document.getElementById('vtTap')"))
        await clk('#vtS [data-act=vtap]');await pg.wait_for_timeout(200)
        check('opens big tap pad in place of keypad', await pg.evaluate("!!document.querySelector('.kptapw #vtTap') && !document.querySelector('#vtS .kp')"))
        await pg.screenshot(path='/tmp/kptap.png')
        await clk('#vtS [data-act=vtapx]');await pg.wait_for_timeout(200)
        check('closes back to keypad', await pg.evaluate("!!document.querySelector('#vtS .kp')"))
        await clk('#vtS [data-act=kpent]')
        for kk in ['2','5']: await clk(f'#vtS [data-act=kpd][data-v="{kk}"]')
        await clk('#vtS [data-act=kpbk]');await clk('#vtS [data-act=kpd][data-v="4"]')
        await pg.keyboard.press('Enter')
        check('last field enter label says 기록', '기록' in await pg.evaluate("document.querySelector('#vtS [data-act=kpent]').textContent"))
        await pg.keyboard.type('145')
        await pg.screenshot(path='/tmp/kp.png')
        v=await pg.evaluate("S.vt.v");print(v)
        check('values typed (hr 120, rr 24, bp 145 via keyboard)', v['hr']==120 and v['rr']==24 and v['bp']==145)
        await pg.keyboard.press('Enter');await pg.wait_for_timeout(800)
        t=get('/rooms/songpa-baro-care/care_patients/h1')['tasks'][0];h=(t.get('h') or [{}])[-1];print(h.get('v'))
        check('enter saves record', h.get('v',{}).get('hr')==120 and h.get('v',{}).get('bp')==145)
        # 체온 390 → 39.0
        await pg.evaluate("(()=>{const p=find('care','h1');vitOpen(p,p.tasks[1])})()");await pg.wait_for_timeout(400)
        await pg.keyboard.type('110');await pg.keyboard.press('Enter');await pg.keyboard.type('30');await pg.keyboard.press('Enter');await pg.keyboard.type('385')
        v=await pg.evaluate("S.vt.v");print('vital',v);check('temperature 385 -> 38.5', v.get('t')==38.5 and v['hr']==110 and v['rr']==30)
        await pg.keyboard.press('Enter');await pg.wait_for_timeout(600)
        # 느린 자동 테스트 서버에서는 저장이 0.6초보다 늦을 수 있어서, 저장될 때까지 최대 8초 기다려요
        for _ in range(40):
            h=next(t for t in get('/rooms/songpa-baro-care/care_patients/h1')['tasks'] if t['id']=='t2').get('h') or [{}]
            if (h[-1].get('v') or {}).get('t')==38.5: break
            await pg.wait_for_timeout(200)
        t2=[t for t in get('/rooms/songpa-baro-care/care_patients/h1')['tasks'] if t['id']=='t2'][0];print((t2.get('h') or [{}])[-1].get('v'))
        check('vital saved', ((t2.get('h') or [{}])[-1].get('v') or {}).get('t')==38.5)
        # 시간 칸 숫자판 (처치표 고치기의 '다음' 시각)
        await pg.evaluate("tkOpen('h1');S.tkTab='plan';S.tkSub=null;S.tkOpenE={t1:true};tkRender()");await pg.wait_for_timeout(500)
        el=await pg.query_selector('[data-tke="t1"] input[type=time]')
        await pg.evaluate("e=>e.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true,cancelable:true}))",el);await pg.wait_for_timeout(300)
        check('time keypad opens', await pg.evaluate("$('#tkpM')&&$('#tkpM').classList.contains('open')"))
        await pg.keyboard.type('2130');tv=await pg.evaluate("$('#tkpV').textContent");await pg.keyboard.press('Enter');await pg.wait_for_timeout(200)
        val=await pg.evaluate("document.querySelector('[data-tke=\"t1\"] input[type=time]').value");print('time',tv,val)
        check('2130 -> 21:30 in field', tv=='21:30' and val=='21:30')
        await pg.evaluate("document.querySelector('[data-tke=\"t1\"] [data-act=tksave]').click()");await pg.wait_for_timeout(500)
        due=await pg.evaluate("(()=>{const t=find('care','h1').tasks.find(x=>x.id==='t1');const d=new Date(t.due);return [d.getHours(),d.getMinutes()]})()");print('due',due)
        check('saved next time 21:30', due==[21,30])
        await pg.evaluate("$('#tk').classList.remove('open')")
        # 범위 밖
        await pg.evaluate("(()=>{const p=find('care','h1');vitOpen(p,p.tasks[0])})()");await pg.wait_for_timeout(400)
        for kk in ['9']: await clk(f'#vtS [data-act=kpd][data-v="{kk}"]')
        await clk('#vtS [data-act=kpent]');await pg.wait_for_timeout(300)
        check('out of range blocked', await pg.evaluate("!!S.vt&&$('#vt').classList.contains('open')"))
        await pg.evaluate("vitClose()")
        # 검진 혈압 숫자판 → 다음 칸
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("peWh('c1','bt','bt')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('390');await pg.keyboard.press('Enter');await pg.wait_for_timeout(400)
        await pg.keyboard.type('152');await pg.keyboard.press('Enter');await pg.wait_for_timeout(400)
        nx=await pg.evaluate("S.wp&&S.wp.k");await pg.keyboard.type('98');await pg.keyboard.press('Enter');await pg.wait_for_timeout(400)
        pe=await pg.evaluate("find('checkup','c1').pe");print(nx,pe)
        check('checkup bt->bp->hr via enter', pe.get('bt')=='39.0' and pe.get('bp')=='152' and nx=='hr' and pe.get('hr')=='98')
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
