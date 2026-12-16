# ❤️ 건강검진 심장 초음파 탭 + 📷 Canon ECHO 보고서 사진 읽기: 자동 계산(LA/Ao·LVIDDN·FS·E/A·TR PG)·차트 O)·평가 제안 (가짜 Firebase)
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
        setp('/labx/songpa-baro-care/'+no,{"t":1,"n":0,"ck":{"2025-06-10":{"wt":5.1,"e_laao":1.32,"e_lvn":1.45,"e_tr":250},"2026-01-05":{"wt":5.4,"e_laao":1.48,"e_lvn":1.58}}})
        return await route.fulfill(json={})
    if r.method=='POST':
        key='-N'+''.join(random.choice(string.ascii_letters) for _ in range(10));setp(path+'/'+key,json.loads(body));return await route.fulfill(json={'name':key})
    v=json.loads(body) if body else None
    setp(path,v if r.method!='DELETE' else None,patch=r.method=='PATCH')
    return await route.fulfill(json=v)

import os
HERE=os.path.dirname(os.path.abspath(__file__))
# 글자 인식(tesseract.js)은 원래 CDN에서 받음 · 인터넷이 막힌 곳에서는 TJ 폴더(npm i tesseract.js@5.1.1 @tesseract.js-data/eng)에서 대신 줌
TJ=os.environ.get('TJ','/tmp/tj/node_modules/')
async def tess_route(route):
    u=route.request.url;fn=u.split('?')[0].split('/')[-1]
    m={'tesseract.min.js':'tesseract.js/dist/tesseract.min.js','worker.min.js':'tesseract.js/dist/worker.min.js'}
    pth=TJ+m[fn] if fn in m else TJ+'tesseract.js-core/'+fn if fn.startswith('tesseract-core') else TJ+'@tesseract.js-data/'+fn.split('.')[0]+'/4.0.0_best_int/'+fn if fn.endswith('.traineddata.gz') else None
    if not pth or not os.path.exists(pth): return await route.continue_()
    await route.fulfill(path=pth,headers={'Content-Type':'application/wasm' if pth.endswith('.wasm') else 'application/javascript','Access-Control-Allow-Origin':'*'})
# 보고서 3장 정답 (사진에 보이는 값)
TRUTH2={'b':{"eAo":10.1,"eLA":17.2,"eLAAo":1.70,"eE":101.7,"eA":100.3,"eEA":1.01,"eDcT":0.123,"eMVA":6.11,"ePHT":0.036,
 "eEDV":24.8,"eESV":2.1,"eSV":22.7,"eEF":91.5,"eFS":61.7,"eIVSd":7.2,"eLVIDd":26.1,"eLVPWd":5.4,"eIVSs":13.2,"eLVIDs":10.0,"eLVPWs":9.7,
 "eLVMd":34,"eLVMs":29,"eMR":680.8,"eMRPG":185.4,"eTR":119.0,"eTRPG":5.7},
 'm':{"eAo":9.6,"eLA":13.0,"eLAAo":1.35,"eE":91.9,"eA":136.5,"eEA":0.67,"eDcT":0.150,"eMVA":5.00,"ePHT":0.044,
 "eEDV":13.9,"eESV":1.1,"eSV":12.8,"eEF":92.1,"eFS":61.8,"eIVSd":6.5,"eLVIDd":20.7,"eLVPWd":6.5,"eIVSs":10.4,"eLVIDs":7.9,"eLVPWs":10.7,
 "eLVMd":25,"eLVMs":20,"eMR":609.3,"eMRPG":148.5,"eTR":192.6,"eTRPG":14.9}}
TRUTH={"eAo":13.0,"eLA":20.8,"eLAAo":1.60,"eE":92.8,"eA":92.8,"eEA":1.00,"eDcT":0.102,"eMVA":7.33,"ePHT":0.030,
 "eEDV":18.5,"eESV":4.2,"eSV":14.3,"eEF":77.3,"eFS":44.0,"eIVSd":5.7,"eLVIDd":23.2,"eLVPWd":5.9,"eIVSs":5.3,"eLVIDs":13.0,"eLVPWs":9.3,
 "eLVMd":25,"eLVMs":16,"eMR":701.2,"eMRPG":196.7,"eTR":271.2,"eTRPG":29.5}

def tess_ready():
    # 글자 인식 파일: TJ 폴더가 있으면 거기서, 없으면 CDN에서 받아야 함 (인터넷 막힌 곳은 TJ 필요)
    if os.path.exists(TJ+'tesseract.js/dist/tesseract.min.js') and os.path.exists(TJ+'@tesseract.js-data/eng/4.0.0_best_int/eng.traineddata.gz'): return True
    import urllib.request
    try: urllib.request.urlopen('https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js',timeout=8);return True
    except Exception: return False

async def main():
    pe={"wt":"3.0","mur":"Grade IV/VI"}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"호피","chartNo":"8454","species":"dog","breed":"말티즈","sex":"M","neu":True,"birth":"2014-03-01","pe":pe,"soap":{"s":"","o":"","a":"","p":""}},
        "c3":{"id":"c3","name":"보리","chartNo":"0012345","species":"dog","sex":"M","neu":True,"birth":"2014-03-01","pe":{"wt":"5"},"soap":{"s":"","o":"","a":"","p":""}},
        "c4":{"id":"c4","name":"모리","chartNo":"2496","species":"dog","sex":"M","neu":True,"birth":"2016-03-01","pe":{"wt":"4"},"soap":{"s":"","o":"","a":"","p":""}},
        "c5":{"id":"c5","name":"베리","chartNo":"11904","species":"dog","sex":"F","neu":True,"birth":"2016-03-01","pe":{"wt":"6"},"soap":{"s":"","o":"","a":"","p":""}},
        "c2":{"id":"c2","name":"나비","chartNo":"0022222","species":"cat","sex":"F","neu":True,"birth":"2018-03-01","pe":{"wt":"4.2","eLA":"19","eAo":"9.5","eIVSd":"6.8","eLVPWd":"5.5"},"soap":{"s":"","o":"","a":"","p":""}}}}}})
    if not tess_ready():
        print('FAIL 글자 인식(tesseract.js) 파일을 못 받음 → 사진 읽기 확인 불가. 인터넷이 막힌 곳이면: mkdir -p /tmp/tj && cd /tmp/tj && npm i tesseract.js@5.1.1 @tesseract.js-data/eng (또는 TJ=폴더/node_modules/)');print('SOME FAILED');return
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and c
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}));errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await ctx.route(re.compile(r'https://(cdn\.jsdelivr\.net|tessdata\.projectnaptha\.com)/.*(tesseract|traineddata).*'),tess_route)
        IMGMAP={'p1':'aortic_mitral','p2':'lv_teichholz','p3':'lvmass_vmax'}  # 📥 가져오기 테스트용 가짜 폴더 사진: 저장소 안 echo_img를 /img/pN.jpg로 내줌
        await pg.route(re.compile(r'http://127\.0\.0\.1:8123/img/(p[123])\.jpg'),lambda r:r.fulfill(path=os.path.join(HERE,'echo_img',IMGMAP[re.search(r'/img/(p\d)',r.request.url).group(1)]+'.jpg'),content_type='image/jpeg'))
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1500)
        # 다른 환축(c3)을 고른 채로 사진을 넣어도 → 사진 속 동물번호 8454 확인 안내
        await pg.evaluate("S.sel.checkup='c1';S.oCat='Echo';render()");await pg.wait_for_timeout(500)
        check('echo tab + photo button', await pg.evaluate("!!document.querySelector('input[data-echo=c1]') && !!document.querySelector('[data-act=echodir]')"))
        imgs=[os.path.join(HERE,'echo_img',x) for x in ('aortic_mitral.jpg','lv_teichholz.jpg','lvmass_vmax.jpg')]
        await pg.set_input_files('input[data-echo=c1]',imgs)
        for _ in range(120):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("!!find('checkup','c1').echoRd"): break
        pe=await pg.evaluate("find('checkup','c1').pe");rd=await pg.evaluate("find('checkup','c1').echoRd")
        wrong={k:(pe.get(k),v) for k,v in TRUTH.items() if pe.get(k) is None or abs(float(pe[k])-v)>1e-9}
        print('read',rd,'wrong',wrong)
        check('all 26 report values read exactly', not wrong)
        check('no cross-check warnings', rd and rd['bad']==[])
        check('chart number matched same patient (no warning)', rd and rd['note']=='')
        o=await pg.evaluate("echoCalc(find('checkup','c1'))");print(o['L'])
        check('LVIDDN from mm: 2.32/3^0.294', o['lvn']==round(2.32/3**0.294,2))
        check('LA/Ao from report 1.6, FS 44', o['laao']==1.6 and o['fs']==44)
        txt=await pg.evaluate("oText(find('checkup','c1'))");print(txt)
        check('chart is clinic format only (no raw 26 lines)', txt.count('심장초음파')==1 and 'LA/AO(<1.6) : 1.60' in txt and 'LVIDD : 23.2' in txt and 'MR Vmax : 7.01' in txt and 'TR Vmax : 2.71' in txt and 'LA Diam' not in txt and 'EDV' not in txt)
        # 원내 차트 예시 그대로 (자동: 진단·역류·STAGE / 고르기: MV·역류면적·Follow up)
        ex=await pg.evaluate("""(()=>{const p={id:'x',name:'t',species:'dog',pe:{wt:'7.4',eLAAo:'1.35',eLVIDd:'20.7',eE:'91.0',eA:'136.0',eMR:'609.0',eTR:'192.0',eMV:'MR with prolapse',eRa:'25~50%',eFu:'3달'}};return echoChart(p)})()""");print(ex)
        check('matches clinic example exactly', ex=='심장초음파\nMMVD\nMMVD : MR, TR\nLA/AO(<1.6) : 1.35\nLVIDD : 20.7\nLVIDDN : 1.15\nLVIDDN(<1.7) : <1.7(정상)\nE    A : 91 136\nMV : MR with prolapse\nLV 역류면적 : 25~50%\nMR Vmax : 6.09\nTR Vmax : 1.92\nSTAGE : B1\nFollow up : 3달')
        ex2=await pg.evaluate("""(()=>{const p={id:'x',name:'t',species:'dog',pe:{wt:'3',eLAAo:'1.85',eLVIDd:'36',eMR:'500',eSt:'C',eDx:'MMVD'}};return echoChart(p)})()""")
        check('picked stage wins over auto', 'STAGE : C' in ex2 and 'LVIDDN(<1.7) : ≥1.7(확대)' in ex2)
        sg=await pg.evaluate("aSugAll(find('checkup','c1')).map(x=>x[0])");print(sg)
        check('MMVD B2 suggested (LA/Ao 1.6 · LVIDDN 1.68 → not both) -> B1', 'MMVD ACVIM stage B1' in sg)
        # 📈 추이: 지난 검진(서버 PC 보관소) + 오늘 → 그래프 · 검진 요약에 심장 값 저장
        sm=await pg.evaluate("ckSum(find('checkup','c1'))");print({k:v for k,v in sm.items() if k.startswith('e_')})
        check('checkup summary keeps echo numbers', sm.get('e_laao')==1.6 and sm.get('e_lvn')==round(2.32/3**0.294,2) and sm.get('e_tr')==271.2)
        await pg.click('[data-act=etr][data-k=laao]')
        for _ in range(30):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("/회 중/.test((document.getElementById('etrst')||{}).textContent||'')"): break
        pts=await pg.evaluate("etrPts(find('checkup','c1'),'laao')");print(pts)
        check('trend has 2 past + today', [x['v'] for x in pts]==[1.32,1.48,1.6] and pts[-1].get('now')==1)
        check('canvas drawn', await pg.evaluate("(()=>{const c=document.getElementById('etrc');return c&&c.width>1000})()"))
        await pg.wait_for_timeout(300);el=await pg.query_selector('#etrc');await el.screenshot(path='/tmp/echo_trend.png')
        await pg.click('[data-act=etr][data-k=tr]');await pg.wait_for_timeout(500)
        check('TR trend skips visits without value', [x['v'] for x in await pg.evaluate("etrPts(find('checkup','c1'),'tr')")]==[250,271.2])
        await pg.click('[data-act=etrx]');await pg.wait_for_timeout(200)
        check('close trend', await pg.evaluate("!document.getElementById('etrc')"))
        el=await pg.query_selector('.osub');await el.screenshot(path='/tmp/echo_read.png')
        # 되돌리기
        await pg.evaluate("document.querySelector('#toast button').click()");await pg.wait_for_timeout(300)
        check('undo clears read values', await pg.evaluate("find('checkup','c1').pe.eLA===undefined && !find('checkup','c1').echoRd"))
        # 다른 환축에 넣으면 안내
        await pg.evaluate("S.sel.checkup='c3';render()");await pg.wait_for_timeout(400)
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면 건너뛰기
        await pg.set_input_files('input[data-echo=c3]',imgs[:1])
        for _ in range(60):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("!!find('checkup','c3').echoRd"): break
        n=await pg.evaluate("find('checkup','c3').echoRd.note");print(n)
        check('warns photo chart no is other patient', '호피' in n)
        # 두 번째 묶음 (2026-12-10 보고서 2마리): 값 26개씩 + 사진 속 차트번호(흰 글자) 확인
        for who,pid,other in (('b','c5','모리'),('m','c4','베리')):
            for src,want in ((who,''),('m' if who=='b' else 'b',other)):
                await pg.evaluate(f"(()=>{{const p=find('checkup','{pid}');p.pe={{wt:'5'}};delete p.echoRd;S.sel.checkup='{pid}';S.oCat='Echo';render()}})()");await pg.wait_for_timeout(400)
                await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면 건너뛰기
                await pg.set_input_files(f'input[data-echo={pid}]',[os.path.join(HERE,'echo_img2',f'{src}{i}.jpg') for i in (1,2,3)])
                for _ in range(120):
                    await pg.wait_for_timeout(1000)
                    if await pg.evaluate(f"!!find('checkup','{pid}').echoRd"): break
                pe=await pg.evaluate(f"find('checkup','{pid}').pe");rd=await pg.evaluate(f"find('checkup','{pid}').echoRd")
                wrong={k:(pe.get(k),v) for k,v in TRUTH2[src].items() if pe.get(k) is None or abs(float(pe[k])-v)>1e-9}
                print(src,'->',pid,'wrong',wrong,'note',rd and rd['note'])
                check(f'set2 {src}: 26 values exact, no ⚠', not wrong and rd['bad']==[])
                check(f'set2 {src} into {pid}: chart no '+('matches' if not want else 'warns '+want), (rd['note']=='') if not want else (want in rd['note']))
        # 파싱: 소수점 빠짐·글자 틀림에도 자릿수로 맞춤, 계산 안 맞으면 ⚠
        r=await pg.evaluate("echoParse(['Ao Dlam 130 mm','LA Diam 20,8 mm','LA/A0 1.70','LV MASSd 25','EDV 18.5 mL','ESV 4.2 mL','SV 14.3 mL'])");print(r)
        check('digits fixed by report decimals', r['v']['eAo']==13.0 and r['v']['eLA']==20.8 and r['v']['eLVMd']==25)
        check('mismatch flagged', set(r['bad'])=={'eLA','eAo','eLAAo'})
        # 계산·제안 (직접 입력)
        await pg.evaluate("(()=>{const p=find('checkup','c1');Object.assign(p.pe,{eLA:'24',eAo:'13',eLVIDd:'36',eTR:'380'})})()")
        o=await pg.evaluate("echoCalc(find('checkup','c1'))")
        check('B2 + PH from manual numbers', o['laao']==1.85 and o['lvn']>=1.7 and 'MMVD ACVIM stage B2' in await pg.evaluate("aSugAll(find('checkup','c1')).map(x=>x[0])") and 'Suspected pulmonary hypertension' in await pg.evaluate("aSugAll(find('checkup','c1')).map(x=>x[0])"))
        c=await pg.evaluate("echoCalc(find('checkup','c2'))");print(c)
        check('cat: no LVIDDN, wall 6.8 mm -> HCM r/o', 'lvn' not in c and c['wall']==6.8 and 'Suspected HCM (cat)' in await pg.evaluate("aSugAll(find('checkup','c2')).map(x=>x[0])"))
        # 📥 초음파 사진 가져오기: 처음엔 폴더 연결 → 방금 저장된 묶음(10분 안)만 읽어 지금 보는 환축에 채움 · 오래된 사진(묶음 밖)은 안 읽음
        await pg.evaluate("""(()=>{const p=find('checkup','c1');p.pe={wt:'3.0'};delete p.echoRd;S.sel.checkup='c1';S.oCat='Echo';render()})()""")
        await pg.evaluate("""(async()=>{const now=Date.now(),mk=async(n,nm,t)=>new File([await (await fetch('/img/'+n+'.jpg')).blob()],nm,{lastModified:t});
          const fs=[await mk('p3','old_other.jpg',now-40*60000),await mk('p1','IMA40.jpg',now-90000),await mk('p2','IMA41.jpg',now-60000),await mk('p3','IMA42.jpg',now-30000)];
          window.PICKS=0;window.FAKEDIR={name:'ECHO',kind:'directory',async *entries(){for(const f of fs)yield [f.name,{kind:'file',getFile:async()=>f}]},queryPermission:async()=>'granted',requestPermission:async()=>'granted'};
          window.showDirectoryPicker=async()=>{PICKS++;return FAKEDIR}})()""")
        await pg.evaluate("EW.saved=null;render()")
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면 건너뛰기
        check('pull + pick buttons', await pg.evaluate("!!document.querySelector('[data-act=echopull]') && !!document.querySelector('input[data-echo=c1]')"))
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면 건너뛰기
        await pg.click('[data-act=echopull]')
        for _ in range(90):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("!!find('checkup','c1').echoRd"): break
        r=await pg.evaluate("[find('checkup','c1').pe.eLAAo,find('checkup','c1').pe.eEDV,find('checkup','c1').pe.eTR,find('checkup','c1').echoRd,PICKS]");print(r)
        check('first pull asks folder once, reads 3 newest into this patient', r[0]=='1.60' and r[1]=='18.5' and r[2]=='271.2' and r[3]['src']==['IMA40.jpg','IMA41.jpg','IMA42.jpg'] and r[4]==1 and '3장' in r[3]['note'])
        await pg.evaluate("(()=>{const p=find('checkup','c1');p.pe={wt:'3.0'};delete p.echoRd;render()})()")
        await pg.evaluate("(document.querySelector('[data-act=pqall]')||{click(){}}).click()");await pg.wait_for_timeout(300)  # 빠른검진 파트 고르기 화면 건너뛰기
        await pg.click('[data-act=echopull]')
        for _ in range(60):
            await pg.wait_for_timeout(1000)
            if await pg.evaluate("!!find('checkup','c1').echoRd"): break
        check('second pull uses remembered folder (no picker)', await pg.evaluate("PICKS===1 && find('checkup','c1').pe.eLAAo==='1.60'"))
        # ⚡ 고른 항목 화면(Echo 서식만 골라 진찰 차트에 쓰는 경우)에도 📥·📷 버튼이 보여야 함
        await pg.evaluate("qls('ckCats',JSON.stringify(['Echo']));ckToQuick('c1')");await pg.wait_for_timeout(400)
        check('quick panel shows echo buttons', await pg.evaluate("!!document.querySelector('.ckcat input[data-echo=c1]') && !!document.querySelector('.ckcat [data-act=echopull]')"))
        await pg.evaluate("S.ckMode=false;qls('ckCats',null);S.ckPid=null;render()")
        # 안내(사진 넣는 법): 처음엔 펼침 · 접으면 이 기기에서 계속 접힘
        await pg.evaluate("qls('echoHelpX',null);S.sel.checkup='c1';S.oCat='Echo';S.ckMode=false;render()");await pg.wait_for_timeout(300)
        check('help open first', await pg.evaluate("document.getElementById('echohelp').open"))
        await pg.click('#echohelp summary');await pg.wait_for_timeout(200);await pg.evaluate("render()");await pg.wait_for_timeout(300)
        check('help stays folded', await pg.evaluate("!document.getElementById('echohelp').open && qls('echoHelpX')==='1'"))
        await b.close();print('errors',errs);print('ALL OK' if ok and not errs else 'SOME FAILED')
asyncio.run(main())
