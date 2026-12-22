# 결과지·수치 회차 기록·48시간 정리 테스트 (가짜 Firebase)
# 실행 시각에 따라 '오늘' 칸이 달라져 실패하지 않게, 항상 낮 12시대인 시간대에서 돌려요 (브라우저도 같은 TZ를 이어받음)
import os,time;os.environ['TZ']='Etc/GMT%+d'%(time.gmtime().tm_hour-12);time.tzset()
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
def run():
  return asyncio.run(main())
async def main():
    now=int(time.time()*1000)
    def nx(t,alt,cre,bun): return {"t":t,"u":"FDC NX700","items":{"GPT-P":f"{alt} U/l","CRE-P":f"{cre} mg/dl","BUN-P":f"{bun} mg/dl","GLU-P":"101 mg/dl"}}
    labv={
     # 입원 중 초코: 최신값(예전 형식)+이전 회차 2개, 마지막 검사가 4일 전 → _keep 필요
     "20231187":{"NX700":nx(now-4*D,160,2.4,48),"NX700@%d"%(now-6*D):nx(now-6*D,320,3.1,70),"NX700@%d"%(now-5*D):nx(now-5*D,240,2.8,61),
                 "BC2800":{"t":now-4*D,"u":"BC-2800VET","items":{"WBC":"21.2 10^3/uL","HCT":"31 %","PLT":"250 10^3/uL"}}},
     # 퇴원 30시간 된 나비(마지막 검사 3일 전) → 보관
     "20240312":{"NX700":nx(now-3*D,60,1.2,25)},
     # 퇴원 50시간 된 두부 → 삭제
     "20210933":{"NX700":nx(now-3*D,60,1.2,25)},
     # 카드 없는 외래: 20시간 전 → 보관, 50시간 전 → 삭제
     "777":{"NX700":nx(now-20*H,50,1.0,20)},
     "888":{"NX700":nx(now-50*H,50,1.0,20)},
    }
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},
      "rooms":{"songpa-baro-care":{"config":{"lab":{"mode":"use"}},"labv":labv,
        "care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"20231187","room":"입원 2병실","species":"dog","breed":"토이푸들","category":"입원","logs":[]},
                         "h3":{"id":"h3","name":"보리","chartNo":"55555","room":"호텔 3","species":"dog","category":"호텔","logs":[]}},
        "discharged_patients":{"d1":{"id":"d1","name":"나비","chartNo":"20240312","species":"cat","dischargedTs":now-30*H,"dischargedAt":"x"},
                               "d2":{"id":"d2","name":"두부","chartNo":"20210933","species":"dog","dischargedTs":now-50*H+60000,"dischargedAt":"x"}}}}})
    ok=True
    def check(name,cond):
        nonlocal ok
        print(("PASS " if cond else "FAIL ")+name);ok=ok and cond
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        errs=[]
        for W,Hh in [(1920,1080),(412,900)]:
            ctx=await b.new_context(viewport={'width':W,'height':Hh})
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and 'net::' not in m.text and errs.append('console:'+m.text));pg.on('response',lambda r:r.status==404 and print('404:',r.url))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
            await pg.add_init_script("try{localStorage.setItem('roomCode','songpa-baro-care')}catch(e){}")
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            if W==1920:
                # 1) 회차 복사
                for i in range(40):
                    L=DB['rooms']['songpa-baro-care']['labv']
                    if ("NX700@%d"%(now-4*D)) in L['20231187']: break
                    await pg.wait_for_timeout(500)
                print('archive after ~%.1fs'%(3.5+i*0.5))
                L=DB['rooms']['songpa-baro-care']['labv']
                check('archive copies latest to NX700@t', ("NX700@%d"%(now-4*D)) in L['20231187'] and ("BC2800@%d"%(now-4*D)) in L['20231187'])
                check('archive keeps same shape t/u/items', set(L['20231187']["NX700@%d"%(now-4*D)].keys())=={'t','u','items'})
                n_put=sum(1 for x in LOG if x.startswith('PUT') and '/labv/' in x)
                await pg.wait_for_timeout(500)
                # 2) labHist dedupe
                hl=await pg.evaluate("labHist('20231187').map(x=>x.uk+'@'+x.t)")
                check('labHist dedupes (4 entries: NX x3 + BC)', len(hl)==4)
                # 3) 정리 규칙
                patch=await pg.evaluate("labPrune()")
                print('prune patch',json.dumps(patch))
                check('active inpatient kept + _keep added', '20231187' not in patch and '20231187/_keep' in patch)
                check('discharged 30h kept', '20240312' not in patch)
                check('discharged >48h removed', patch.get('20210933',1) is None)
                check('outpatient 20h kept', '777' not in patch)
                check('outpatient 50h removed', patch.get('888',1) is None)
                await pg.wait_for_timeout(400)
                L=DB['rooms']['songpa-baro-care']['labv']
                check('DB updated by patch', '888' not in L and '20210933' not in L and '_keep' in L['20231187'])
                # 두번째 prune: _keep 이미 있으니 다시 안 씀
                await pg.evaluate("ST.labv.v['20231187']._keep={t:Date.now()};ST.labv.v['20240312']._keep={t:Date.now()};delete ST.labv.v['888'];delete ST.labv.v['20210933']")
                patch2=await pg.evaluate("labPrune()")
                check('second prune no rewrite', '20231187/_keep' not in (patch2 or {}))
                # 4) 버튼 + 결과지
                await pg.evaluate("S.room='care';render()");await pg.wait_for_timeout(500)
                n3=await pg.evaluate("rptBtn(S.p.care.find(p=>p.id==='h3'))");check('no button for patient without results', n3=='')
                await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(500)
                nbtn=await pg.evaluate("document.querySelectorAll('[data-act=rptopen]').length")
                check('결과지 button only on card with results', nbtn==1)
                before=len(LOG)
                await pg.click('[data-act=rptopen]');await pg.wait_for_timeout(2500)
                fr=pg.frame_locator('#rptF')
                st=await fr.locator('#st').inner_text()
                print('frame status:',st)
                check('embedded uses care note data (no extra DB GET)', not any(x.startswith('GET') and ('labv' in x or 'patients' in x) for x in LOG[before:]))
                pn=await fr.locator('#pn').input_value();check('pet name filled', pn=='초코')
                rows=await fr.locator('#tb tr').count();check('rows = latest day only (4 NX + 3 CBC)', rows==7)
                gs=await fr.locator('#gsel .chip').count();print('graph chips',gs,await fr.locator('#gsel').inner_text())
                check('graph items with >=2 points', gs>=3)
                frame=[x for x in pg.frames if 'report.html' in x.url][0]
                gsel=await frame.evaluate("GSEL");print('default graph',gsel);check('default graph = abnormal first', gsel[:2]==['CRE','BUN'] or 'CRE' in gsel)
                cm=await frame.evaluate("document.getElementById('cm').value");print('auto comment:',cm)
                src=await frame.evaluate("document.getElementById('out').src")
                import base64;open('/tmp/embed.png','wb').write(base64.b64decode(src.split(',')[1]))
                # gate
                await frame.click('#copy');await pg.wait_for_timeout(300)
                tst=await frame.evaluate("document.getElementById('toast').textContent");check('send blocked until checked', '체크' in tst)
                # 7) 열어 둔 결과지에 새 결과 자동 반영 (고친 값·체크는 지킴)
                await frame.fill('#tb tr:nth-child(1) input[data-f=v]','155');await pg.wait_for_timeout(500)
                await frame.evaluate("(()=>{const i=ROWS.findIndex(r=>r.it&&r.it.k==='GLU');const el=document.querySelector(`#tb input[data-f=on][data-i='${i}']`);el.click()})()");await pg.wait_for_timeout(500)
                await frame.check('#chk')
                t2=now-4*D+3600000
                L=DB['rooms']['songpa-baro-care']['labv']['20231187'];L['BC2800']={"t":t2,"u":"BC-2800VET","items":{"WBC":"19.0 10^3/uL","HCT":"33 %","PLT":"260 10^3/uL"}};L['AU10V']={"t":t2,"u":"IMMUNO AU10V","items":{"SDMA":"22 ug/dL"}}
                await pg.evaluate("rsEv({path:'/labv/20231187/BC2800',data:{t:%d,u:'BC-2800VET',items:{WBC:'19.0 10^3/uL',HCT:'33 %%',PLT:'260 10^3/uL'}}},false);rsEv({path:'/labv/20231187/AU10V',data:{t:%d,u:'IMMUNO AU10V',items:{SDMA:'22 ug/dL'}}},false)"%(t2,t2))
                await pg.wait_for_timeout(2500)
                rows2=await frame.evaluate("ROWS.map(r=>[r.it?r.it.k:r.n,r.v,r.on])");print('rows after live',rows2)
                d2={k:(v,on) for k,v,on in rows2}
                check('live: new machine row added (SDMA)', d2.get('SDMA',[None])[0]=='22')
                check('live: unedited value updated (WBC 19.0)', d2.get('WBC',[None])[0]=='19.0')
                check('live: edited value kept (ALT 155)', d2.get('ALT',[None])[0]=='155')
                check('live: unchecked row kept off (GLU)', d2.get('GLU',[None,True])[1]==False)
                check('live: confirm check reset', not await frame.is_checked('#chk'))
                check('live: toast shown', '반영' in await frame.evaluate("document.getElementById('toast').textContent"))
                again=await frame.evaluate("sbRefresh()");check('live: no-op when nothing new', again==False)
                await pg.click('[data-act=rptclose]');await pg.wait_for_timeout(300)
                # 8) 검사 완료 알림에 결과지 바로 열기
                await pg.evaluate("rsEv({path:'/lis/ev',data:{t:Date.now()-1000,kind:'recv',title:'base',body:'x'}},false)");await pg.wait_for_timeout(200)
                await pg.evaluate("rsEv({path:'/lis/ev',data:{t:Date.now(),kind:'done',title:'✅ 검사 완료 · 초코 #20231187',body:'CBC (자동 완료)'}},false)");await pg.wait_for_timeout(400)
                tb=await pg.evaluate("[...document.querySelectorAll('#toast button')].map(b=>b.textContent)");print('toast buttons',tb)
                check('done toast has 결과지 button', '📄 결과지' in tb)
                await pg.click('#toast button');await pg.wait_for_timeout(1500)
                check('done toast opens result sheet', await pg.evaluate("!!document.querySelector('#rptM.open #rptF')"))
                await pg.evaluate("rsEv({path:'/lis/ev',data:{t:Date.now()+5,kind:'done',title:'✅ 검사 완료 · 모르는 #99999',body:'x'}},false)");await pg.wait_for_timeout(400)
                check('no button for unknown patient', await pg.evaluate("document.querySelectorAll('#toast button').length")==0)
                await pg.click('[data-act=rptclose]');await pg.wait_for_timeout(300)
                check('modal closes & iframe removed', await pg.evaluate("!document.querySelector('#rptM.open')&&!document.querySelector('#rptF')"))
                # 5) labItems today-only still works
                await pg.evaluate("ST.labv.v['20231187']['NX700@'+Date.now()]={t:Date.now(),u:'x',items:{'GPT-P':'99 U/l'}}")
                li=await pg.evaluate("labItems({chartNo:'20231187'})");check('labItems today latest only', [{k:x[k] for k in ('uk','n','v')} for x in li]==[{'uk':'NX700','n':'GPT-P','v':'99 U/l'}])  # t·d(시각·희석)은 뒤에 붙은 필드
                await pg.screenshot(path='/tmp/card.png')
            else:
                await pg.evaluate("S.room='care';render()");await pg.wait_for_timeout(500)
                await pg.click('[data-act=sel][data-id=h1]');await pg.wait_for_timeout(500)
                await pg.click('[data-act=rptopen]');await pg.wait_for_timeout(2500)
                await pg.screenshot(path='/tmp/mobile.png')
            await ctx.close()
        # 6) standalone page (승인된 기기)
        ctx=await b.new_context(viewport={'width':1200,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.add_init_script("localStorage.setItem('sbauth',JSON.stringify({rt:'R'}))")
        await pg.goto('http://127.0.0.1:8123/report.html?no=20231187');await pg.wait_for_timeout(2500)
        check('standalone loads & names', (await pg.input_value('#pn'))=='초코')
        check('standalone graph present', await pg.evaluate("Object.keys(SERIES).length")>=3)
        await pg.check('#chk');await pg.click('#save');await pg.wait_for_timeout(300)
        # 승인 안 된 기기
        ctx2=await b.new_context();pg2=await ctx2.new_page();pg2.on('pageerror',lambda e:errs.append(str(e)))
        await pg2.goto('http://127.0.0.1:8123/report.html');await pg2.wait_for_timeout(1500)
        check('unapproved device message', '승인' in await pg2.inner_text('#st'))
        # 9) 📈 이전 기록 불러오기 (서버 PC 보관소 흉내)
        before=await pg.evaluate("SERIES.CRE.length")
        await pg.click('#arch')
        for i in range(20):
            await pg.wait_for_timeout(500)
            if await pg.evaluate("!!EXTRA['20231187']"): break
        await pg.wait_for_timeout(500)
        after=await pg.evaluate("SERIES.CRE.length");print('CRE points',before,'->',after,await pg.inner_text('#archst'))
        check('archive: old records merged into graph', after==before+3)
        check('archive: status text', '합쳤어요' in await pg.inner_text('#archst'))
        check('archive: client removed labx copy', get('/labx/songpa-baro-care/20231187') is None)
        check('archive: table still latest day', await pg.evaluate("ROWS.find(r=>r.it&&r.it.k==='CRE').v")=='2.4')
        ARCH['mode']='deny'
        await pg.click('#arch');await pg.wait_for_timeout(3500)
        print('deny st:',await pg.inner_text('#archst'),await pg.evaluate("[ARCH,document.getElementById('arch').disabled]"))
        check('archive: rule denied message', '규칙' in await pg.inner_text('#archst'))
        ARCH['mode']='off'
        await pg.click('#arch');await pg.wait_for_timeout(42000)
        check('archive: timeout message', '응답하지 않아요' in await pg.inner_text('#archst'))
        check('archive: stale request removed on timeout', get('/rooms/songpa-baro-care/labreq/20231187') is None)
        src=await pg.evaluate("document.getElementById('out').src")
        import base64;open('/tmp/arch.png','wb').write(base64.b64decode(src.split(',')[1]))
        await b.close()
        print('errors',errs)
        print('ALL OK' if ok and not errs else 'SOME FAILED')
run()
