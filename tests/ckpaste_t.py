# 📥 차트 글 붙여넣기 → 서식 채우기 · 📂 지난 값 · ⭐ 프리셋 · 🎤 숫자 말로 넣기 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/ckpaste_t.py
import json,re,asyncio,random,string
from playwright.async_api import async_playwright
DB={}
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
        setp('/labx/songpa-baro-care/'+mm.group(1),{"t":1,"n":0,"ck":{"2026-03-01":{"wt":7.0}},"ckpe":{"d":"2026-03-01","pe":{"liver":"NRF","gb":"sludge (mobile)","spl":"NRF","kid_a":"NRF","kid_b":"NRF","ub":"NRF","mur":"No murmur"}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)

CHART='''CC : 건강검진 프리미엄 / 혼합 광견병 접종
건강검진
PE)
Mentation : BAR
Mucous membrane : pink
Skin turgor : normal
CRT : <1.5sec
BCS) : 6~7/9
Body Temperature) : 38.8
Blood pressure) : # sys 90 (마취 상태)
Heart rate) : 156
Respiratory Rate) : 28
AUS) : Heart murmur G2
Eye : OSOD
Menace-----------------2+2+
PLR---------------------2+2+
EAR : nrf
Dent : CI=1~2/3, GI=0~1/3 / 우측 아래 유치 어금니
Skin : normal
Lymph node : nrf

X-ray)
Thoracic : nrf
Abdomen : 복강내 지방 다량

US)
Liver : nrf
GB : 슬러지 소량
kidney : RT:43.1mm, LT:41.6mm
양측 신장 형태 양호
stomach : nrf
pancreas : nrf
urinary bladder : 방광 슬러지 약간 있음, 방광벽 양호

CE/P)
신체검사상 과체중
1. 체중감량
'''
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"나비","chartNo":"0009001","species":"cat","breed":"KSH","sex":"M","neu":True,"birth":"2017-01-01","pe":{},"soap":{"s":"","o":"","a":"","p":""}}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.add_init_script("window.SpeechRecognition=class{constructor(){window.__rec=this}start(){}stop(){}abort(){}}")   # 가짜 마이크
        # 다른 기기 기록이 들어온 순간: 카드가 새것으로 바뀜. 기다렸다 적는 기능이 처음 찾은 카드에 적으면 "했어요"만 뜨고 사라짐
        IN="()=>{const p=find('checkup','c1'),v={};S.p.checkup.forEach(x=>{v[x.id]=JSON.parse(JSON.stringify(x))});onRoom('checkup')(v);return find('checkup','c1')!==p}"
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("ckPre=()=>{};setRoom('checkup')");await pg.wait_for_timeout(1500)
        await pg.evaluate("S.sel.checkup='c1';render()");await pg.wait_for_timeout(400)
        # 1) 파서
        R=await pg.evaluate("(t)=>{const r=ckParse(t,find('checkup','c1'));return {h:r.hits.map(x=>x.q+'='+x.v),m:r.miss,ap:r.ap.length}}",CHART)
        print('hits',R['h']);print('miss',R['m'],'ap',R['ap'])
        H=dict(x.split('=',1) for x in R['h'])
        check('PE basics', H.get('ment')=='BAR' and H.get('mm')=='pink' and H.get('turg')=='NRF' and H.get('crt')=='<1.5sec' and H.get('bcs')=='7/9')
        check('vitals numbers', H.get('bt')=='38.8' and H.get('bp')=='90' and H.get('hr')=='156' and H.get('rr')=='28')
        check('murmur G2', H.get('mur')=='Grade II/VI')
        check('eye menace/plr both +', H.get('menace_a')=='+' and H.get('menace_b')=='+' and H.get('plr_a')=='+' and H.get('plr_b')=='+')
        check('ear all normal', H.get('yw_a')=='-' and H.get('ma_b')=='-')
        check('dent CI/GI max + retained', H.get('calc')=='2' and H.get('ging')=='1' and '유치' in H.get('rdec',''))
        check('skin & LN normal', H.get('skin')=='NRF' and H.get('lnmd_a')=='NRF' and H.get('lnpo_b')=='NRF')
        check('XR thorax all NRF', H.get('xcs')=='NRF' and H.get('xlp')=='NRF' and H.get('xt')=='NRF' and H.get('xsk')=='NRF')
        check('XR abdomen comment', '복강내 지방' in H.get('xan',''))
        check('US liver/stomach/pancreas NRF', H.get('liver')=='NRF' and H.get('stom')=='NRF' and H.get('panc')=='NRF')
        check('US GB sludge', H.get('gb')=='sludge (mobile)')
        hasKidl=await pg.evaluate("!!ckRowOf('kidl')[1]");print('kidl field present',hasKidl)
        check('US kidney length both sides + shape NRF', H.get('kidl_a')=='43.1' and H.get('kidl_b')=='41.6' and H.get('kid_a')=='NRF')
        check('US bladder sediment', H.get('ub')=='sediment')
        check('A/P lines skipped', R['ap']>=2 and not any('체중감량' in x for x in R['m']))
        check('few misses', len(R['m'])<=3)
        # 2) 창 열고 적용
        await pg.evaluate("ckPasteOpen('c1')");await pg.wait_for_timeout(400)
        await pg.evaluate("(t)=>{document.getElementById('ckpT').value=t;ckPasteRead()}",CHART);await pg.wait_for_timeout(300)
        n=await pg.evaluate("document.querySelectorAll('[data-ckpq]').length");print('rows',n);check('rows listed', n>=20)
        await pg.screenshot(path='/tmp/ckpaste.png')
        # 못 읽은 줄 하나에 칸 지정 → 학습
        await pg.evaluate("(()=>{const s=document.querySelector('[data-ckpm]');if(s){s.value='xan'}})()")
        await pg.evaluate("ckPasteApply()");await pg.wait_for_timeout(500)
        pe=await pg.evaluate("find('checkup','c1').pe");print('pe keys',len(pe))
        check('applied to pe', pe.get('mur')=='Grade II/VI' and pe.get('kidl_a')=='43.1' and pe.get('gb')=='sludge (mobile)')
        check('tabs stamped as checked today (same as typing)', await pg.evaluate("!!(find('checkup','c1').peOk||{}).US"))
        learned=await pg.evaluate("ckSynLearned()");print('learned',learned)
        # 3) 📂 지난 값: 빈 칸만
        await pg.evaluate("(()=>{const p=find('checkup','c1');delete p.pe.spl;p.pe.gb='NRF';save('checkup')})()")
        await pg.evaluate("void ckLastFill('c1','US')");await pg.wait_for_timeout(300)
        check('card replaced while waiting for the server PC', await pg.evaluate(IN))
        try: await pg.wait_for_function("(find('checkup','c1').pe||{}).spl==='NRF'",timeout=15000)
        except Exception: pass
        pe=await pg.evaluate("find('checkup','c1').pe")
        check('last fill: empty spl filled, existing gb kept', pe.get('spl')=='NRF' and pe.get('gb')=='NRF')
        check('ckPeLast stored', await pg.evaluate("!!(S.ckPeLast&&S.ckPeLast['9001']&&S.ckPeLast['9001'].d==='2026-03-01')"))
        await pg.evaluate("S.oCat='US';render()");await pg.wait_for_timeout(300)
        el=await pg.query_selector('.osub');await el.screenshot(path='/tmp/ckpaste_hdr.png')
        t=await pg.evaluate("document.body.innerText");check('buttons in tab header', '📥 붙여넣기' in t and '📂 지난 값' in t and '⭐＋' in t)
        # 4) ⭐ 프리셋
        await pg.evaluate("window.prompt=()=>'노령묘 기본'");await pg.evaluate("ckPresetSave('c1','US')");await pg.wait_for_timeout(300)
        P=await pg.evaluate("ckPresets()");print('presets',P);check('preset saved', 'US' in P and P['US'][0]['n']=='노령묘 기본' and P['US'][0]['v'].get('ub')=='sediment' and (not hasKidl or P['US'][0]['v'].get('kidl_a')=='43.1'))
        await pg.evaluate("(()=>{const p=find('checkup','c1');p.pe={};save('checkup')})()")
        await pg.evaluate("ckPresetApply('c1','US','노령묘 기본')");await pg.wait_for_timeout(300)
        pe=await pg.evaluate("find('checkup','c1').pe");check('preset applied', pe.get('ub')=='sediment' and pe.get('spl')=='NRF')
        # 5) 🎤 숫자
        L=await pg.evaluate("ckNumParse('체온 38.8 심박 120 호흡 24 혈압 150 브이에이치에스 10점5 신장 오른쪽 43 왼쪽 41 안압 오른쪽 15 왼쪽 16').map(x=>x.q+'='+x.v)")
        print('num',L)
        check('number dictation parse', all(x in L for x in ['bt=38.8','hr=120','rr=24','bp=150','vhs=10.5','iop_b=15','iop_a=16']) and (not hasKidl or ('kidl_a=43' in L and 'kidl_b=41' in L)))
        await pg.evaluate("()=>{const b=document.createElement('button');document.body.appendChild(b);ckDictNum(b,'c1')}")
        rep=await pg.evaluate(IN);await pg.evaluate("__rec.onresult({results:[[{transcript:'체온 38.8 심박 120'}]]})");await pg.wait_for_timeout(200)
        pe=await pg.evaluate("find('checkup','c1').pe");check('dictated numbers stay when the card is replaced while speaking', rep and pe.get('bt')=='38.8' and pe.get('hr')=='120')
        # 6) 검사지 사진 읽기(수액 계산): 읽는 동안 카드가 바뀌어도 값이 남음
        v=await pg.evaluate("""async()=>{S.p.lab_fluid=[{id:'f1',name:'초코'}];window.Tesseract={recognize:()=>new Promise(ok=>{window.__ocr=()=>ok({data:{text:'HCO3 18.5'}})})};
          labOcr('f1',{files:[new Blob(['x'])],value:''});await new Promise(z=>setTimeout(z,100));S.p.lab_fluid=S.p.lab_fluid.map(x=>JSON.parse(JSON.stringify(x)));__ocr();await new Promise(z=>setTimeout(z,300));return (S.p.lab_fluid[0].lab||{}).hco3}""")
        check('lab photo value stays when the card is replaced while reading', v==18.5)
        print('errors',errs)
        await b.close()
    print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
