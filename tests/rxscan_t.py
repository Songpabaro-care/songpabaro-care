# 💊 처방 용량 스캐너: 채팅창 버튼, Rx 표 영역만 잘라 읽기(개인정보 칸 제외), 용량 경고 표시
import json,re,asyncio,hashlib,sys
from playwright.async_api import async_playwright
ETAG = '--noetag' not in sys.argv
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
    for k in ks[:-1]: o=o[int(k)] if isinstance(o,list) else o.setdefault(k,{})
    if isinstance(o,list):  # 배열의 한 칸만 쓰기 (tasks/3, logs/57)
        i=int(ks[-1]);o.extend([None]*(i+1-len(o)));o[i]={**(o[i] or {}),**v} if patch else v
    elif v is None: o.pop(ks[-1],None)
    elif patch: o.setdefault(ks[-1],{}).update(v)
    else: o[ks[-1]]=v
def et(v): return 'null_etag' if v is None else hashlib.md5(json.dumps(v,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
H={"Access-Control-Allow-Origin":"*","Access-Control-Expose-Headers":"ETag"}
async def handle(route):
    r=route.request;u=r.url
    if 'accounts:signUp' in u: return await route.fulfill(json={"localId":"UIDtest99ZZ","idToken":"T","refreshToken":"R","expiresIn":"3600"})
    if 'securetoken' in u: return await route.fulfill(json={"user_id":"UIDtest99ZZ","id_token":"T","refresh_token":"R","expires_in":"3600"})
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if not m: return await route.abort()
    path=m.group(1); hd=r.headers
    await asyncio.sleep(0.15)
    if r.method=='GET':
        if hd.get('accept')=='text/event-stream':
            return await route.fulfill(status=200,headers={"Content-Type":"text/event-stream"},body="event: put\ndata: "+json.dumps({"path":"/","data":get(path)})+"\n\n")
        v=get(path);h=dict(H)
        if ETAG and hd.get('x-firebase-etag')=='true': h['ETag']=et(v)
        return await route.fulfill(status=200,headers=h,content_type='application/json',body=json.dumps(v))
    body=r.post_data
    if ETAG and r.method=='PUT' and hd.get('if-match') and hd.get('if-match')!=et(get(path)):
        return await route.fulfill(status=412,headers=H,json=get(path))
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(headers=H,json=v)

import time
LOG=[]
def ok(name,cond,info=''):
    LOG.append(('OK ' if cond else 'FAIL ')+name+(' · '+str(info) if info else ''))
async def tapx(pg,sel,i=0):
    l=pg.locator(sel).nth(i)
    for k in range(3):
        try:
            await l.scroll_into_view_if_needed(timeout=4000);await l.tap(timeout=4000);break
        except Exception as e:
            if k==2:LOG.append('FAIL tap '+sel+' · '+str(e).split(chr(10))[0][:90])
            await pg.wait_for_timeout(400)
    await pg.wait_for_timeout(450)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        pg=await (await b.new_context(viewport={"width":1280,"height":760})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');fcShow()}");await pg.wait_for_timeout(800)
        ok('채팅창 머리에 💊 처방 스캔 버튼이 안 보임(12/27부터 처방 화면이 대신함) · 다른 버튼은 그대로',await pg.evaluate("()=>{const v=q=>{const b=document.querySelector('#fchat '+q);return !!b&&b.offsetHeight>0};return !v('#fcRx')&&v('#fcVh')&&v('#fcCh')&&v('#fcPl')&&v('#fcMin')}"))
        await pg.evaluate("rxsOpen()");await pg.wait_for_timeout(300)
        ok('패널 열림',await pg.evaluate("()=>!document.getElementById('fcRxP').hidden"))
        # 글자 인식 결과(가짜) → 분석
        TXT="SAMe 200mg mg/kg 10 13.95 30 2 60 PO 0 0 배종현\nFamotidine 10mg mg/kg 5 139.5 30 2 60 PO 0 0\nMetoclopramide 3.84mg mg/kg 0.2 14.53 30 2 60 PO\nZorbexin 50mg mg/kg 2.5 13.95 30 2 60 PO"
        await pg.evaluate("t=>rxsAnalyze(t)",TXT);await pg.wait_for_timeout(200)
        h=await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-o').innerText")
        ok('체중을 총량 칸으로 계산(4.65)',RXSC_OK(h,'4.65'),h[:80])
        ok('파모티딘 5mg/kg 경고',('파모티딘' in h) and ('5배' in h))
        ok('기준 없는 약은 못 봤다고 표시',('Zorbexin' in h) and ('못 봤어요' in h))
        ok('정상 약은 정상 표시',('SAMe' in h))
        # 고양이·병원 설정·정제 단위·고위험약
        await pg.evaluate("t=>{RXSC.man=true;RXSC.bw=4;RXSC.cat=true;rxsAnalyze(t)}","Tramadol 50mg mg/kg 4 3 30 2 60 PO\nEnrofloxacin 50mg mg/kg 5 3 30 2 60 PO\nFamotidine 10mg tab 1 3 30 2 60 PO\nButorphanol 10mg/mL mg/kg 0.2 1 1 1 1 IV\nInsulin 4 U")
        h2=await pg.evaluate("()=>document.querySelector('#fcRxP .rxs-o').innerText")
        ok('고양이 트라마돌 4mg/kg 경고(기준 1~2)',('트라마돌' in h2) and ('많아요' in h2 or '배' in h2),h2[:60])
        ok('정제 단위: 10mg 1정 ÷ 4kg = 2.5mg/kg 파모티딘 경고',('2.5 mg/kg' in h2))
        ok('고위험약(부토르파놀·인슐린) 이중확인 표시',h2.count('고위험약')>=2,h2.count('고위험약'))
        # 소수점 복원: 총량 칸의 점이 전부 빠져 읽혀도(1.105→1105) 총량=용량×체중×횟수×일수÷함량 으로 복원
        T2="\n".join(["Sildenafil 100mg mg/kg 3 1105 7 2 14 PO","*Pimobendan 10mg mg/kg 0.35 1289 7 2 14 PO","Spironolactone 25mg mg/kg 1.85 2725 7 2 14 PO","Theophylline 200mg mg/kg 15 2761 7 2 14 PO","Torsemide 2.5mg mg/kg 1.9 27983 7 2 14 PO","Amlodipine Smg mg/kg 0.2 1473 7 2 14 PO","Benazepril 10mg mg/kg 0.25 092 7 2 14 PO","Famotidine 10mg mg/kg 0.5 1841 7 2 14 PO","Metoclopramide 3.84mg mg/kg 0.2 1918 7 2 14 PO","Sevelamer 800mg mg/kg 30 1381 7 2 14 PO"])
        r=await pg.evaluate("t=>{RXSC.man=false;const rows=rxsParse(t);return {bw:rxsBw(rows),tot:rows.map(r=>r.tot),st:rows.map(r=>r.st)}}",T2)
        ok('총량 소수점 복원·체중 2.63',r['bw']==2.63 and r['tot'][:5]==[1.105,1.289,2.725,2.761,27.983] and r['tot'][6]==0.92,r)
        ok('Smg → 5mg',r['st'][5]==5)
        r=await pg.evaluate("t=>{const rows=rxsParse(t+'\\nFamotidine 10mg mg/kg 5 1.841 7 2 14 PO');const f=rows[rows.length-1];return {d:f.d,fix:f.fixD}}",T2)
        ok('총량에 점이 있고 용량 점이 빠지면 용량 보정(5→0.5)',r['d']==0.5 and bool(r['fix']),r)
        r=await pg.evaluate("t=>{const rows=rxsParse(t.replace('mg/kg 1.9 27983','mg/kg 19 27983'));const j=rows.map(x=>rxsJudge(x,2.63,false)).find(x=>x.name==='토르세미드');return {lv:j.lv,msg:j.msg}}",T2)
        ok('용량·총량 점이 둘 다 빠져 읽히면 ⛔/⚠ + 1.9 또는 19 둘 다 안내',r['lv']>=1 and '1.9 또는 19' in r['msg'],r)
        # 닫으면 새로 시작 (결과·체중·고양이 선택·읽은 글자 비움) → 다시 열어 또 쓸 수 있음
        await pg.evaluate("()=>{RXSC.man=true;RXSC.bw=9;RXSC.cat=true;rxsAnalyze('Famotidine 10mg mg/kg 5 139.5 30 2 60 PO')}");await pg.wait_for_timeout(200)
        await pg.click('#fcRxP [data-r=x]');await pg.wait_for_timeout(200)
        ok('닫으면 패널 숨김',await pg.evaluate("()=>document.getElementById('fcRxP').hidden"))
        await pg.evaluate("rxsOpen()");await pg.wait_for_timeout(300)
        s0=await pg.evaluate("()=>({rows:RXSC.rows.length,bw:RXSC.bw,cat:RXSC.cat,man:!!RXSC.man,txt:RXSC.txt,out:document.querySelector('#fcRxP .rxs-o').innerHTML,bwv:document.querySelector('#fcRxP [data-r=bw]').value,sp:document.querySelector('#fcRxP [data-r=sp]').value})")
        ok('다시 열면 비어 있음(결과·체중·종 선택 초기화)',s0['rows']==0 and s0['bw']==0 and not s0['cat'] and not s0['man'] and s0['txt']=='' and s0['out']=='' and s0['bwv']=='' and s0['sp']=='dog',s0)
        await pg.evaluate("t=>rxsAnalyze(t)",TXT);await pg.wait_for_timeout(200)
        ok('다시 읽어도 됨(체중 자동 4.65)',await pg.evaluate("()=>RXSC.bw")==4.65)
        # 잘라내기: 개인정보 영역(위쪽)은 글자 인식으로 안 넘어감
        await pg.evaluate("""()=>{window.__sent=null;rxsRead=async cv=>{window.__sent=[cv.width,cv.height,cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data.slice(0,4).join()]};
          const c=document.createElement('canvas');c.width=1000;c.height=500;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,1000,250);g.fillStyle='#000';g.fillRect(0,250,1000,250);rxsCrop(c)}""")
        await pg.wait_for_timeout(300)
        bx=await pg.locator('#rxsCrop canvas').bounding_box()
        ok('잘라내기 화면 표시',bx is not None)
        await pg.mouse.move(bx['x']+bx['width']*.1,bx['y']+bx['height']*.6);await pg.mouse.down();await pg.mouse.move(bx['x']+bx['width']*.9,bx['y']+bx['height']*.95,steps=5);await pg.mouse.up()
        await pg.get_by_text('② 이 영역만 읽기').click();await pg.wait_for_timeout(300)
        sent=await pg.evaluate("()=>window.__sent")
        ok('드래그한 아래쪽(검정)만 넘어감, 위쪽(흰색) 안 넘어감',bool(sent) and sent[2].startswith('0,0,0'),sent)
        await pg.screenshot(path='/tmp/rxs.png')
        # 색으로 SOAP 찾기: 화면 공유 영상처럼 얇은 왼쪽 경계선 색이 번져도, 옆 모니터에 비슷한 파란 띠가 있어도 맨 왼쪽 SOAP 패널을 고름 (Laboratory 패널 아님)
        r=await pg.evaluate("""()=>{const mk=(W,ox,decoy)=>{const c=document.createElement('canvas');c.width=W;c.height=1080;const g=c.getContext('2d');g.fillStyle='rgb(240,240,240)';g.fillRect(0,0,W,1080);
            const f=(col,x,y,w,h)=>{g.fillStyle=col;g.fillRect(ox+x,y,w,h)};
            if(decoy){g.fillStyle='rgb(186,205,230)';g.fillRect(200,229,700,21)}
            f('rgb(184,207,233)',3,229,774,21);f('rgb(184,207,233)',783,229,374,21);f('rgb(184,207,233)',1163,229,240,21);
            f('rgb(21,74,147)',8,234,190,11);f('rgb(21,74,147)',790,234,190,11);
            f('rgb(130,151,174)',1,229,2,780);f('rgb(118,153,199)',777,229,4,780);f('rgb(118,153,199)',1157,229,4,380);
            f('rgb(0,0,0)',60,700,500,14);return rxsFindSoap(c)};return [mk(1920,0,false),mk(3840,1920,true)]}""")
        a,b2=r
        ok('색으로 SOAP 찾기: 왼쪽 경계선이 번져도 SOAP(맨 왼쪽)을 고름',bool(a) and a['x']<=8 and 760<=a['w']<=780 and 250<=a['y']<=258 and a['y']+a['h']>=990,a)
        ok('옆 모니터에 비슷한 파란 띠가 있어도 SOAP을 고름',bool(b2) and 1920<=b2['x']<=1928 and 760<=b2['w']<=780,b2)
        # SOAP에 진료 기록이 여러 개 쌓여 있으면 RX 줄부터 다음 기록 머리줄 전까지만
        r=await pg.evaluate("""()=>{const L=['[초진] 2026-12-05 13:18 문석준 재진','Tx/Rx Unit Qty','RX','Famotidine 10mg mg/kg 0.5 1.92 6 2 12 PO','Tramadol 50mg mgkg 2 1.536 6 2 12 PO','[초진] 2026-12-05 13:14 이호종','RX','Cephalexin 500mg mg/kg 20 1.536 6 2 12 PO'].map(t=>({t,b:null}));const P=rxsPick(L);return {a:P.a,k:P.kept.map(l=>l.t),n:rxsParse(P.kept.map(l=>l.t).join('\\n')).length}}""")
        ok('여러 기록 중 첫 RX 묶음만 읽음(다음 기록 처방 안 섞임)·mgkg도 읽음',r['a']==2 and r['n']==2 and not any('Cephalexin' in x for x in r['k']),r)
        r=await pg.evaluate("""()=>{const L=['RX','검사-혈액 회 1','[재진] 2026-11-27 18:13 문석준','RX','Cephalexin 500mg mg/kg 20 1.536 6 2 12 PO','Famotidine 10mg mg/kg 0.5 1.92 6 2 12 PO'].map(t=>({t,b:null}));const P=rxsPick(L);return {a:P.a,n:rxsParse(P.kept.map(l=>l.t).join('\\n')).length}}""")
        ok('첫 RX 묶음에 처방 줄이 없으면 다음 RX 묶음',r['a']==3 and r['n']==2,r)
        # 처방 총량이 다른 체중(5.33) 기준이면 차트 체중(5.05)을 넣었을 때 알려 줌 (5% 차이도) · 주사 줄은 경로 SC 표시
        await pg.evaluate("()=>{const p=document.getElementById('fcRxP');if(p.hidden)document.getElementById('fcRx').click()}");await pg.wait_for_timeout(200)
        r=await pg.evaluate("""()=>{RXSC.txt='Cephalexin 500mg mg/kg 30 4.477 7 2 14 PO\\nFamotidine 10mg mg/kg 0.5 3.731 7 2 14 PO\\nPrednisolone, prednisone (PDS) Inj. mg/kg 0.5 0 1 1 1 sC';RXSC.man=true;RXSC.bw=5.05;rxsAnalyze(RXSC.txt);return {auto:RXSC.auto,h:document.querySelector('#fcRxP .rxs-o').innerText}}""")
        ok('처방 총량 체중 5.33 ≠ 입력 5.05 경고·주사 SC 표시',r['auto']==5.33 and '5.33kg 기준' in r['h'] and ' SC' in r['h'],r['h'][:300])
        # 결과가 길어 아래로 스크롤해도 제목줄·✕는 위에 붙어 있어 바로 닫을 수 있음
        await pg.evaluate("()=>{const p=document.getElementById('fcRxP');if(p.hidden)document.getElementById('fcRx').click()}");await pg.wait_for_timeout(300)
        await pg.evaluate("()=>{const p=document.getElementById('fcRxP');p.querySelector('.rxs-o').innerHTML='<div style=\"height:1600px\">긴 결과</div>';p.scrollTop=99999}");await pg.wait_for_timeout(300)
        r=await pg.evaluate("()=>{const p=document.getElementById('fcRxP'),x=p.querySelector('[data-r=x]'),a=p.getBoundingClientRect(),c=x.getBoundingClientRect(),e=document.elementFromPoint(c.x+c.width/2,c.y+c.height/2);return {st:p.scrollTop,top:Math.round(c.top-a.top),hit:e===x}}")
        ok('스크롤해도 ✕ 닫기가 위에 보이고 눌림',r['st']>500 and 0<=r['top']<=12 and r['hit'],r)
        await pg.screenshot(path='/tmp/rxs_sticky.png')
        await pg.click('#fcRxP [data-r=x]');await pg.wait_for_timeout(200)
        ok('스크롤한 채로 ✕ 누르면 닫힘',await pg.evaluate("()=>document.getElementById('fcRxP').hidden"))
        print('\n'.join(LOG));print('errors',errs);await b.close()
def RXSC_OK(h,w): return w in h
try:
    asyncio.run(main())
except Exception as e:
    print('\n'.join(LOG));print('CRASH',str(e).split(chr(10))[0][:200])
