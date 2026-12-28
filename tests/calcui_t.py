# 🧮 계산 탭: 환축 한 줄 카드 · 최근/전체 계산기 · 넓은 화면 왼쪽 목록 · 특이사항은 수액·교정에서만 · 빠른 용량 · 복사 첫 줄 환축 정보 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/ckseg_t.py [--shots]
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
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"0077","species":"dog","bw":"3.42","category":"입원","logs":[]},
        "h2":{"id":"h2","name":"나비","chartNo":"88","species":"cat","bw":"4","category":"입원","logs":[]}}}}})
    ok=True
    def check(n,c,info=''):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        for W in (390,900,1280):
          ctx=await b.new_context(viewport={'width':W,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
          await ctx.add_init_script("try{localStorage.removeItem('calcRecent');localStorage.removeItem('cpvC')}catch(e){}")
          await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
          await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
          tag=f'[{W}] '
          await pg.evaluate("setRoom('calc')");await pg.wait_for_timeout(500)
          wide=await pg.evaluate('cWide()')
          if W==900: check(tag+'tablet uses wide layout', wide)
          check(tag+'patient bar', await pg.evaluate("!!document.querySelector('.cpbar select[data-cw=pid]')&&!!document.querySelector('.cpbar [data-cw=bw]')"))
          await pg.select_option('select[data-cw=pid]','h1');await pg.wait_for_timeout(500)
          check(tag+'weight auto', await pg.evaluate("S.cw.bw")=='3.42')
          if wide:
            check(tag+'side list', await pg.evaluate("document.querySelectorAll('.cside .cli').length")==14)
            check(tag+'no strip on wide', await pg.evaluate("!document.querySelector('.cstrip')"))
          else:
            check(tag+'strip shown', await pg.evaluate("!!document.querySelector('.cstrip')"))
            await pg.click('[data-act=call]');await pg.wait_for_timeout(200)
            check(tag+'all list opens', await pg.evaluate("document.querySelectorAll('.cgrp [data-act=cchip]').length")==14)
          # 🥗 다이어트 급여 계산기(병원 홈페이지 diet/)를 새 창으로 여는 버튼: 넓은 화면은 왼쪽 목록 맨 위, 폰은 ☰ 전체 계산기 옆
          dl=await pg.evaluate("[...document.querySelectorAll('.cext')].map(a=>{const r=a.getBoundingClientRect();return [a.getAttribute('href'),a.target,a.rel,!!a.closest('.cside,.cstrip'),r.left>=0&&r.right<=innerWidth&&r.top+scrollY>=0&&r.bottom+scrollY<=innerHeight,Math.round(r.height)]})")
          check(tag+'다이어트 버튼 1개 · 홈페이지 주소를 새 창으로', len(dl)==1 and dl[0][:2]==['https://www.baroah.co.kr/diet/','_blank'] and 'noopener' in dl[0][2], dl)
          check(tag+'다이어트 버튼이 처음 화면에서 바로 보임 · 누르기 쉬운 높이', len(dl)==1 and dl[0][3] and dl[0][4] and dl[0][5]>=36, dl)
          # 최근 계산기 4개 + ☰ 전체 계산기 버튼이 옆으로 밀려나지 않고 줄바꿈 (폰)
          await pg.evaluate("localStorage.setItem('calcRecent',JSON.stringify(['mix','ins','fluid','cri']));S.ck='bic';S.cAll=false;render()");await pg.wait_for_timeout(200)
          if not wide:
            br=await pg.evaluate("(()=>{const s=document.querySelector('.cstrip'),c=s.querySelector('.call').getBoundingClientRect();return [Math.round(c.right),innerWidth,s.scrollWidth>s.clientWidth]})()")
            check(tag+'전체 계산기 버튼이 화면 안에', br[0]<=br[1] and not br[2], br)
          # 도부+니트로 합제: 3.42kg · 도부5·니트로1 · 50mL · 2mL/h → 25시간
          await pg.evaluate("S.ck='dn';render()");await pg.wait_for_timeout(200)
          dn=await pg.evaluate("document.getElementById('cres').textContent")
          check(tag+'합제 도부 원액 2.052 ml·니트로 0.205 ml', '2.052' in dn and '0.205' in dn, dn[:120])
          check(tag+'합제 혼합 확인 필요 문구', '약사·제조사 확인 필요' in dn and '계산식' in dn)
          check(tag+'합제 기본값 설정·되돌리기 버튼', await pg.evaluate("!!document.querySelector('[data-act=fxcfg]')&&!!document.querySelector('[data-act=dnreset]')"))
          await pg.locator('[data-cin=dn_rb]').fill('12');await pg.wait_for_timeout(250)
          check(tag+'합제 용량 범위 경고', '문헌 상한 10' in await pg.evaluate("document.getElementById('cres').textContent"))
          await pg.click('[data-act=dnreset]');await pg.wait_for_timeout(250)
          check(tag+'기본값으로 되돌리면 니트로 1', await pg.evaluate("document.querySelector('[data-cin=dn_rb]').value")=='1')
          # special conditions only for fluid-type
          await pg.evaluate("S.ck='kcl';render()");await pg.wait_for_timeout(200)
          check(tag+'cfx shown on kcl', await pg.evaluate("!!document.querySelector('.cfx')"))
          check(tag+'cfx folded by default', await pg.evaluate("!document.querySelector('.cfx [data-act=cbgt]')"))
          await pg.click('[data-act=cfxt]');await pg.wait_for_timeout(200)
          check(tag+'cfx opens', await pg.evaluate("document.querySelectorAll('.cfx [data-act=cbgt]').length")>5)
          await pg.click('.cfx [data-act=cbgt]');await pg.wait_for_timeout(200)
          check(tag+'cfx stays open after pick', await pg.evaluate("!!document.querySelector('.cfx [data-act=cbgt].sel')"))
          await pg.evaluate("S.cv.bg_f='';S.cfxO=undefined;S.cAll=false;render()")
          await pg.click('[data-act=cchip][data-k=cri]' if wide else '[data-act=call]');await pg.wait_for_timeout(200)
          if not wide: await pg.click('.cgrp [data-act=cchip][data-k=cri]');await pg.wait_for_timeout(200)
          check(tag+'cfx hidden on cri', await pg.evaluate("!document.querySelector('.cfx')"))
          check(tag+'recent saved', await pg.evaluate("JSON.parse(localStorage.getItem('calcRecent'))[0]")=='cri')
          if not wide: check(tag+'all list closes after pick', await pg.evaluate("!document.querySelector('.cgrp')"))
          qd=await pg.evaluate("[...document.querySelectorAll('.cqd [data-act=cset]')].map(b=>b.dataset.v).join()")
          check(tag+'quick dose 5..20', qd=='5,10,15,20', qd)
          await pg.click('.cqd [data-v="10"]');await pg.wait_for_timeout(200)
          check(tag+'quick dose fills', await pg.evaluate("document.querySelector('[data-cin=cr_dose]').value")=='10')
          await pg.locator('[data-cin=cr_rate]').fill('5');await pg.wait_for_timeout(300)
          t=await pg.evaluate("S.ctext")
          check(tag+'copy header has patient', t.split('\n')[0]=='[CRI 계산] 초코 (0077) · 3.42 kg · 개', t.split('\n')[0])
          check(tag+'copy has dose line', '• Dobutamine 10 ug/kg/min' in t, t)
          check(tag+'result 3.283 (병원 기본값 도부 12.5mg/ml)', '3.283' in await pg.evaluate("document.getElementById('cres').textContent"))
          check(tag+'preview open + hint', await pg.evaluate("document.querySelector('.cpvd').open&&document.querySelector('.chint').textContent.includes('Ctrl+V')"))
          await pg.click('.cpvd summary');await pg.wait_for_timeout(200)
          check(tag+'fold remembered', await pg.evaluate("localStorage.getItem('cpvC')")=='1')
          await pg.locator('[data-cin=cr_rate]').fill('6');await pg.wait_for_timeout(300)
          check(tag+'stays folded on update', await pg.evaluate("!document.querySelector('.cpvd').open"))
          await pg.click('[data-act=clog]');await pg.wait_for_timeout(300)
          lg=await pg.evaluate("S.p.care.find(x=>x.id==='h1').logs[0].text")
          check(tag+'care log without patient header', lg.startswith('[CRI 계산] / • Dobutamine'), lg[:60])
          if SHOTS:
            await pg.evaluate("localStorage.removeItem('cpvC');calcUpdate()");await pg.screenshot(path=f'/tmp/calcui_{W}.png',full_page=True)
          await ctx.close()
        check('no page errors',not errs,errs[:3])
        await b.close()
    print('ALL PASS' if ok else 'SOME FAILED');sys.exit(0 if ok else 1)
asyncio.run(main())
