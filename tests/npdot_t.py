# ⌨ 점(.) 있는 숫자판: 검진 VHS·VLAS·요비중·안압·체중, 바이탈 체온, 환축 카드 체온, 마취 기록 (가짜 Firebase)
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
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"Barotab1","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"호두","chartNo":"1207","species":"dog","bw":"5.83","category":"입원","logs":[],
        "anes":[{"id":"a1","start":now-12*60000,"bw":5.8,"asa":"II","proc":"중성화","ck":[],"rows":[],"drugs":[],"events":[],"by":"t"}],
        "tasks":[{"id":"t2","name":"바이탈 측정","due":now-10*60000,"every":4}]}},
        "checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"77","species":"dog","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        clk=lambda sel:pg.evaluate(f"document.querySelector('{sel}').click()")
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        pe=lambda:pg.evaluate("find('checkup','c1').pe")
        # VHS: 화면 숫자판으로 1 0 . 5
        await pg.evaluate("peWh('c1','vhs','vhs')");await pg.wait_for_timeout(300)
        check('VHS opens keypad (no wheel) with dot key', await pg.evaluate("!!$('#wpS .kp [data-v=\".\"]') && !$('#wpS .whl')"))
        for kk in ['1','0','.','5']: await clk(f'#wpS [data-act=kpd][data-v="{kk}"]')
        check('display shows 10.5', (await pg.evaluate("$('#kpPe').textContent"))=='10.5')
        await clk('#wpS [data-act=kpent]');await pg.wait_for_timeout(300)
        v=await pe();print(v);check('VHS saved 10.5 in 4 taps', v.get('vhs')=='10.5')
        # 소수 자리 넘치면 무시 · 점 두 번 무시
        await pg.evaluate("peWh('c1','vhs','vhs')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('9..75');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        v=await pe();check('extra dot/decimal ignored (9..75 -> 9.7)', v.get('vhs')=='9.7')
        # VLAS 키보드
        await pg.evaluate("peWh('c1','vlas','vlas')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('2.1');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        check('VLAS 2.1', (await pe()).get('vlas')=='2.1')
        # 요비중: 1025 -> 1.025, 1.03 -> 1.030
        await pg.evaluate("peWh('c1','sg','sg')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('1025');shown=await pg.evaluate("$('#kpPe').textContent");await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        check('SG 1025 -> 1.025', shown=='1.025' and (await pe()).get('sg')=='1.025')
        # 안압: 정수만 (점 칸 없음)
        await pg.evaluate("peWh('c1','iop_a','iop')");await pg.wait_for_timeout(300)
        check('IOP has no dot key', await pg.evaluate("!$('#wpS .kp [data-v=\".\"]') && !!$('#wpS .kp .kpno')"))
        await pg.keyboard.type('2.2');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        v=await pe();print(v);check('IOP 22 (dot ignored)', v.get('iop_a')=='22')
        # 체중 12.4
        await pg.evaluate("peWh('c1','wt','wt')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('12.4');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        check('weight 12.4', (await pe()).get('wt')=='12.4')
        # 범위 밖 막기
        await pg.evaluate("peWh('c1','vhs','vhs')");await pg.wait_for_timeout(300)
        await pg.keyboard.type('20');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        check('VHS 20 blocked (sheet stays open, value kept)', await pg.evaluate("$('#wpM').classList.contains('open')") and (await pe()).get('vhs')=='9.7')
        await pg.evaluate("$('#wpM').classList.remove('open')")
        # 휠로 바꾸기 / 다시 숫자판
        await pg.evaluate("peWh('c1','vhs','vhs')");await pg.wait_for_timeout(300)
        await clk('#wpS [data-act=kpmode]');await pg.wait_for_timeout(300)
        check('toggle to wheel', await pg.evaluate("!!$('#wpS .whl') && !$('#wpS .kp')"))
        await clk('#wpS [data-act=kpmode]');await pg.wait_for_timeout(300)
        check('toggle back to keypad', await pg.evaluate("!!$('#wpS .kp')"))
        await pg.evaluate("$('#wpM').classList.remove('open')")
        # 바이탈 체온 점으로
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(800)
        await pg.evaluate("(()=>{const p=find('care','h1');vitOpen(p,p.tasks[0])})()");await pg.wait_for_timeout(400)
        await pg.keyboard.type('110');await pg.keyboard.press('Enter');await pg.keyboard.type('30');await pg.keyboard.press('Enter')
        check('vitals temp shows dot key', await pg.evaluate("!!$('#vtS .kp [data-v=\".\"]')"))
        await pg.keyboard.type('38.6');v=await pg.evaluate("S.vt.v");print(v)
        check('vitals temp 38.6 via dot', v.get('t')==38.6)
        await pg.keyboard.press('Enter')
        sv=lambda:((get('/rooms/songpa-baro-care/care_patients/h1')['tasks'][0].get('h') or [{}])[-1].get('v') or {}).get('t')==38.6
        for _ in range(60):   # 저장은 0.3~0.65초 걸림(원래 앱도 같음) → 정해진 0.6초 대신 들어올 때까지 최대 3초 기다림
            if sv(): break
            await pg.wait_for_timeout(50)
        check('vital saved 38.6', sv())
        # 환축 카드 체온 칸
        await pg.evaluate("wpOpen('h1','bt')");await pg.wait_for_timeout(300)
        check('card BT keypad', await pg.evaluate("!!$('#wpS .kp') && !$('#wpS .whl')"))
        await pg.keyboard.type('38.2');await pg.keyboard.press('Enter');await pg.wait_for_timeout(300)
        check('card BT 38.2 in draft', await pg.evaluate("getDraft('h1').f.bt")=='38.2')
        # 마취 기록
        await pg.evaluate("anOpen('h1')");await pg.wait_for_timeout(500)
        check('anesthesia cells are keypad boxes', await pg.evaluate("document.querySelectorAll('#anBody .whcols .kpv').length")==7 and await pg.evaluate("!$('#anBody .whl') && !!$('#anKp .kp')"))
        await clk('#anBody .kpv[data-k=temp]');await pg.keyboard.type('37.4');await pg.keyboard.press('Enter')
        kf=await pg.evaluate("S.anKf");await pg.keyboard.type('1.5')
        await clk('#anBody .kpv[data-k=hr]');await pg.keyboard.type('88');shown=await pg.evaluate("$('#anBody .kpv[data-k=hr]').textContent")
        await clk('#anBody .kpv[data-k=iso]');await pg.keyboard.press('Enter');await pg.wait_for_timeout(500)
        rows=get('/rooms/songpa-baro-care/care_patients/h1')['anes'][0].get('rows') or [];print(kf,shown,rows)
        r=rows[-1] if rows else {}
        check('anesthesia enter moves temp->iso, last enter records', kf=='iso' and shown=='88' and r.get('temp')==37.4 and r.get('iso')==1.5 and r.get('hr')==88)
        await clk('#anBody .kpv[data-k=temp]');await pg.keyboard.type('36.0')
        check('low temp 36.0 cell marked red while typing', await pg.evaluate("$('#anBody .whc[data-k=temp]').classList.contains('bad')"))
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
