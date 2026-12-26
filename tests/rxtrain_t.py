# 📚 처방 스캐너 학습 자료 모으기(TR): 꺼져 있으면 아무것도 안 보냄 · ✓/✗ 입력 · TR-yyyymmdd-NNN 번호 · 저장 전 개인정보 점검 · 처방 표 부분만 잘라 보냄 · 방 밖(labx)→막히면 방 안(rxtq) · 닫으면 비움
# 가짜 글자 인식기·가짜 서버 PC(받아 가면 칸을 비움)로 시험해요 (tesseract·실제 캡처 필요 없음) · 저장소 폴더에서 `python3 -m http.server 8123` 후 실행
import json,re,asyncio,os,sys,base64,io,datetime
sys.argv=[sys.argv[0]]
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rxscan_t.py'),encoding='utf-8').read().split('\nasync def main():')[0]
exec(src)
SRV={'puts':[],'mode':'take','deny_labx':False,'deny_rxtn':False}
async def handle2(route):
    r=route.request;u=r.url
    m=re.match(r'https://[^/]+firebasedatabase\.app(/.*?)\.json',u)
    if m:
        path=m.group(1)
        mm=re.match(r'/(labx|rooms)/songpa-baro-care/(rxtu|rxtq)/(TR-[\w-]+)$',path)
        if mm and r.method=='PUT':
            if mm.group(1)=='labx' and SRV['deny_labx']: return await route.fulfill(status=401,json={'error':'Permission denied'})
            SRV['puts'].append((mm.group(1),mm.group(2),mm.group(3),json.loads(r.post_data)))
            if SRV['mode']=='take': return await route.fulfill(json={})   # 서버 PC가 가져가고 칸을 비움 → 확인 때 null
        if path.endswith('/rxtn') and r.method=='PUT' and SRV['deny_rxtn']: return await route.fulfill(status=403,json={'error':'Permission denied'})
        if path.endswith('/rxtn') and r.method=='GET' and SRV['deny_rxtn']: return await route.fulfill(status=403,json={'error':'Permission denied'})
    return await handle(route)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{}}}})
    today=datetime.date.today().strftime('%Y%m%d')
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=(__import__('glob').glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0],args=['--no-sandbox']);errs=[]
        pg=await (await b.new_context(viewport={"width":1280,"height":900})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));dlg=[];pg.on('dialog',lambda d:(dlg.append(d.message),asyncio.ensure_future(d.dismiss())))
        await pg.route(re.compile(r'^https://'),handle2)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3000)
        await pg.evaluate("()=>{qls('fchat','1');fcShow();RXT.gap=30;RXT.tries=8}");await pg.wait_for_timeout(600)
        await pg.evaluate("rxsOpen()");await pg.wait_for_timeout(300)
        # 가짜 글자 인식기: 첫 번째 읽기는 표 전체(맨 위에 환자 정보 줄), 그다음은 숫자 칸 두 번째 읽기
        FAKE="""()=>{window.Tesseract=window.Tesseract||{};let n=0;const W=(t,y0,y1)=>{const w=t.split(' ');return {text:t,bbox:{x0:10,x1:700,y0,y1},words:[{text:w[0],bbox:{x0:10,x1:90,y0,y1}},{text:'mg/kg',bbox:{x0:300,x1:350,y0,y1}},{text:'PO',bbox:{x0:600,x1:630,y0,y1}}]}};
          const lines=[W('홍길동 010-1234-5678 보호자 김철수',5,25),{text:'RX',bbox:{x0:10,x1:40,y0:100,y1:118},words:[]},W('Famotidine 10mg mg/kg 05 0825 3 2 6 PO 0 0',130,150),W('Pimobendan 5mg mg/kg 0.25 3.125 25 2 50 PO 0 0',160,180),W('Amlodipine 5mg mg/kg 0.1 1.4 14 1 14 PO 0 0',190,210),{text:'다음 기록 메모',bbox:{x0:10,x1:300,y0:300,y1:320},words:[]}];
          RXW=Promise.resolve({setParameters:async()=>{},recognize:async()=>{n++;return n===1?{data:{lines,text:lines.map(l=>l.text).join('\\n')}}:{data:{text:'0.5\\n'}}}});
          const c=document.createElement('canvas');c.width=760;c.height=400;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,760,400);g.fillStyle='#000';g.font='16px sans-serif';g.fillText('table',20,140);g.fillText('top',20,20);g.fillText('below',20,310);return c}"""
        READ="""async()=>{const c=await("""+FAKE+""")();await rxsRead(c);return {tc:!!RXSC.tc,to:RXSC.to,w:RXSC.tc&&RXSC.tc.width,h:RXSC.tc&&RXSC.tc.height,ct:RXSC.ct,rows:RXSC.rows.length,dg:RXSC.dg,lb:RXSC.lb}}"""
        n0=len(SRV['puts'])
        # --- 1) 처음엔 꺼짐: 아무것도 안 보임·안 보냄 ---
        st=await pg.evaluate("()=>({on:rxtOn(),cb:document.querySelector('#fcRxP [data-r=ton]').checked,hid:document.querySelector('#fcRxP .rxt-h').hidden})")
        ok('처음엔 꺼져 있음(체크 안 됨·안내 숨김)',st=={'on':False,'cb':False,'hid':True},st)
        r=await pg.evaluate(READ);await pg.wait_for_timeout(300)
        ok('꺼져 있으면 읽어도 사진을 안 잘라 둠',r['rows']==3 and not r['tc'],r)
        ok('꺼져 있으면 ✓/✗ 안 보임',await pg.evaluate("()=>document.querySelectorAll('#fcRxP .rxt-f').length")==0)
        await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(200)
        ok('꺼져 있으면 저장 호출해도 아무것도 안 보냄',len(SRV['puts'])==n0 and not any('rxt' in x for x in LOG if 'PUT' in x))
        # --- 2) 켜기 → 다시 읽기: 처방 표 부분만 잘림 ---
        await pg.click('#fcRxP [data-r=ton]');await pg.wait_for_timeout(300)
        ok('켜면 기기에 저장(rxtOn)',await pg.evaluate("()=>rxtOn()&&qls('rxtOn')==='1'"))
        r=await pg.evaluate(READ);await pg.wait_for_timeout(400)
        ok('켠 뒤 읽으면 사진 보관(메모리)',r['tc'],r)
        ok('잘라낸 곳은 RX 줄 근처부터(맨 위 환자 정보 줄 y 5~25는 밖)',r['to'][1]>=90 and r['h']<=140 and r['h']>=60,r)
        ok('잘라낸 곳의 글자에 환자 정보 줄·아래 기록 줄이 없음',('홍길동' not in r['ct']) and ('010' not in r['ct']) and ('다음 기록' not in r['ct']) and 'Famotidine' in r['ct'],r['ct'])
        ok('두 번째 읽기로 점을 되살린 줄을 기록(dg)',len(r['dg'])==1 and 'mg/kg 05 ' in list(r['dg'].values())[0],r['dg'])
        ok('줄 좌표(lb) 3줄',len(r['lb'])==3,r['lb'])
        ok('줄마다 작은 ✗ 틀림 버튼만(3줄) · ✓ 맞음·모두 ✓ 버튼은 없음',await pg.evaluate("()=>[document.querySelectorAll('#fcRxP .rxt-f [data-r=tbad]').length,document.querySelectorAll('#fcRxP [data-r=tok]').length,document.querySelectorAll('#fcRxP [data-r=tall]').length]")==[3,0,0])
        ok('아무것도 안 눌러도 저장 버튼이 켜져 있음(강제 확인 없음)',not await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').disabled"))
        ok('입력 칸은 ✗를 누르기 전엔 접혀 있음',await pg.evaluate("()=>document.querySelectorAll('#fcRxP input[data-rt]').length")==0)
        su=await pg.evaluate("()=>[rxtSus({}),rxtSus({unsure:1}),rxtSus({ambD:[1,2]}),rxtSus({fixD:'05 → 0.5'}),rxtSus({unit:'mg/cat'})]")
        ok('앱이 수상하게 본 줄만 확인 필요(unsure·ambD·fixD·mg/cat)',su==[False,True,True,True,True],su)
        # --- 3) ✓/✗ 입력 ---
        await pg.locator('#fcRxP .rxt-f[data-i="0"] [data-r=tbad]').click();await pg.wait_for_timeout(150)
        ok('✗ 누르면 올바른 용량·총량 칸이 나옴',await pg.evaluate("()=>document.querySelectorAll('#fcRxP .rxt-f[data-i=\"0\"] input[data-rt]').length")==4)
        await pg.fill('#fcRxP .rxt-f[data-i="0"] input[data-rt=d]','0.5');await pg.fill('#fcRxP .rxt-f[data-i="0"] input[data-rt=tot]','8.25')
        await pg.locator('#fcRxP .rxt-f[data-i="2"] [data-r=tbad]').click();await pg.fill('#fcRxP .rxt-f[data-i="2"] input[data-rt=d]','1');await pg.wait_for_timeout(100)
        ok('틀렸다고 알린 줄 2개',await pg.evaluate("()=>rxtWrong()")==2)
        await pg.locator('#fcRxP .rxt-f[data-i="1"] [data-r=tbad]').click();await pg.locator('#fcRxP .rxt-f[data-i="1"] [data-r=tbad]').click();await pg.wait_for_timeout(100)
        ok('다시 누르면 접히고 틀림 표시도 풀림',await pg.evaluate("()=>[document.querySelectorAll('#fcRxP .rxt-f[data-i=\"1\"] input').length,rxtWrong()]")==[0,2])
        ok('입력한 값이 ✓/✗ 다시 그려도 남음',await pg.evaluate("()=>{rxtRow(0);return document.querySelector('#fcRxP .rxt-f[data-i=\"0\"] input[data-rt=d]').value}")=='0.5')
                # --- 4) 저장 전 개인정보 점검 ---
        sc=await pg.evaluate("()=>[rxtScan('Famotidine 10mg mg/kg 0.5 8.25'),rxtScan('RX\\n010-1234-5678'),rxtScan('x\\n010 1234 5678'),rxtScan('김 철 수'),rxtScan('홍길동'),rxtScan('보호자 이름'),rxtScan('캡슐'),rxtScan('Famotidine 10mg mg/kg 01 3 2 6')]")
        ok('깨끗한 처방 줄은 통과',sc[0]=='',sc)
        ok('전화번호 모양(하이픈·띄어쓰기)은 막음',bool(sc[1]) and bool(sc[2]) and '전화' in sc[1],sc)
        ok('한글 이름 줄(띄어 읽혀도)은 막음, 약 단위 낱말은 통과',bool(sc[3]) and bool(sc[4]) and sc[6]=='',sc)
        ok('보호자·전화 낱말은 막음',bool(sc[5]),sc)
        ok('숫자 줄(01 3 2 6)을 전화번호로 오해하지 않음',sc[7]=='',sc)
        await pg.evaluate("()=>{RXSC.ct+='\\n010-1234-5678'}");n1=len(SRV['puts'])
        await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(300)
        m1=await pg.inner_text('#fcRxP .rxs-m')
        ok('전화번호가 보이면 저장을 막고 이유를 알려 줌(아무것도 안 보냄)',len(SRV['puts'])==n1 and '막았어요' in m1 and '전화번호' in m1,m1)
        await pg.evaluate("()=>{RXSC.ct=RXSC.ct.replace('\\n010-1234-5678','\\n김철수')}")
        await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(300)
        m1=await pg.inner_text('#fcRxP .rxs-m')
        ok('한글 이름 줄이 보여도 막음',len(SRV['puts'])==n1 and '한글 이름' in m1,m1)
        await pg.evaluate("()=>{RXSC.ct=RXSC.ct.replace('\\n김철수','')}")
        await pg.fill('#fcRxP .rxt-f[data-i="0"] input[data-rt=d]','abc')
        await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(300)
        ok('올바른 값이 숫자가 아니면 막음',len(SRV['puts'])==n1 and '숫자' in await pg.inner_text('#fcRxP .rxs-m'))
        await pg.fill('#fcRxP .rxt-f[data-i="0"] input[data-rt=d]','0.5')
        # --- 5) 저장: 방 밖(labx)으로 보냄 · TR 번호 · 내용 ---
        await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').click()");await pg.wait_for_timeout(1200)
        P=SRV['puts'][n1:]
        ok('labx/rxtu 로 1번 보냄',len(P)==1 and P[0][0]=='labx' and P[0][1]=='rxtu',[x[:3] for x in P])
        id1=P[0][2] if P else ''
        ok('번호 TR-yyyymmdd-001',id1==f'TR-{today}-001',id1)
        body=P[0][3];meta=json.loads(body['m']);raw=base64.b64decode(body['j'])
        ok('사진은 JPEG',raw[:3]==b'\xff\xd8\xff',raw[:4])
        try:
            from PIL import Image
            im=Image.open(io.BytesIO(raw));ok('사진은 처방 표 부분 크기(화면 전체 760x400이 아님)',im.size==(meta['crop']['w'],meta['crop']['h']) and im.size[1]<=140 and im.size[0]<=760,im.size)
        except Exception as e: ok('사진 크기 확인',False,e)
        ok('JSON 번호·앱 버전·종',meta['id']==id1 and re.match(r'^버전 \d+/\d+ \d+:\d+$',meta['appv']) and meta['sp']=='dog',(meta['id'],meta['appv']))
        ok('줄 3개: wrong · unreviewed · wrong ("맞음"으로는 저장 안 함)',[x['human'] for x in meta['rows']]==['wrong','unreviewed','wrong'] and not any('ok' in x for x in meta['rows']),[x['human'] for x in meta['rows']])
        ok('틀림 줄에만 올바른 값(h), 안 본 줄엔 없음',meta['rows'][0]['h']=={'d':0.5,'tot':8.25} and meta['rows'][2]['h']=={'d':1.0} and 'h' not in meta['rows'][1],meta['rows'][0].get('h'))
        ok('앱이 읽은 값·읽은 방법(dg·l0)·줄 좌표가 들어감',meta['rows'][0]['d']==0.5 and meta['rows'][0]['dg']==1 and 'mg/kg 05 ' in meta['rows'][0]['l0'] and len(meta['rows'][0]['bb'])==4,meta['rows'][0])
        flat=json.dumps(meta,ensure_ascii=False)
        ok('JSON에 환자 이름·전화·체중 없음',not re.search(r'홍길동|김철수|010|"bw"|"auto"|"man"',flat),flat[:200])
        ok('저장됨 표시 + 같은 읽기 두 번째 저장은 막음',('저장됐' in await pg.inner_text('#fcRxP .rxs-m') or '저장했' in await pg.inner_text('#fcRxP .rxs-m')) and await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').disabled"))
        await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(200)
        ok('이미 저장한 읽기는 다시 안 보냄',len(SRV['puts'])==n1+1)
        s=await pg.evaluate("()=>rxtStat()")
        ok('이 기기 통계: 1건·틀림 알린 줄 2·소수점1(0.1→1)·총량1(825→8.25)',(s['n'],s['bad'],s['dp'],s['tw'],s['sw'],s['nw'])==(1,2,1,1,0,0),s)
        sm=await pg.evaluate("()=>rxtSum()")
        ok('요약 한 줄: 저장 N건 · 틀렸다고 알려 준 줄 M개(…) · 정확도 % 는 안 보여 줌','저장 1건' in sm and '틀렸다고 알려 준 줄 2개' in sm and '소수점 1' in sm and '%' not in sm,sm)
        # --- 6) 번호는 날짜별 순번으로 올라감 ---
        r=await pg.evaluate(READ);await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').click()");await pg.wait_for_timeout(1000)
        ok('아무 줄도 안 눌러도 저장됨(전부 unreviewed) · 두 번째 번호 -002',SRV['puts'][-1][2]==f'TR-{today}-002' and all(x['human']=='unreviewed' for x in json.loads(SRV['puts'][-1][3]['m'])['rows']),SRV['puts'][-1][2])
        # --- 7) labx가 막히면 방 안(rxtq)으로 · 번호 칸도 막히면 이 기기 순번 ---
        SRV['deny_labx']=True;SRV['deny_rxtn']=True;await pg.evaluate("()=>{RXT.mode=null;qls('rxtSeq',null)}")
        await pg.evaluate(READ);await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').click()");await pg.wait_for_timeout(1200)
        L=SRV['puts'][-1]
        ok('labx 거절 → rooms/rxtq 로 보냄',L[0]=='rooms' and L[1]=='rxtq',L[:3])
        ok('번호 칸이 막혀도 번호는 TR-날짜-NNN(이 기기 순번 001)',L[2]==f'TR-{today}-001',L[2])
        SRV['deny_labx']=False;SRV['deny_rxtn']=False
        # --- 8) 서버 PC가 안 가져가면 실패를 알리고 칸을 지움 ---
        SRV['mode']='keep';await pg.evaluate("()=>{RXT.mode=null}")
        await pg.evaluate(READ);await pg.wait_for_timeout(300)
        await pg.evaluate("()=>document.querySelector('#fcRxP [data-r=tsave]').click()");await pg.wait_for_timeout(3500)
        mk=await pg.inner_text('#fcRxP .rxs-m')
        ok('서버 PC가 안 가져가면 실패 안내',('가져가지 않았어요' in mk) and await pg.evaluate("()=>!RXSC.sv"),mk)
        SRV['mode']='take'
        # --- 9) 끄면 다시 아무것도 안 보임·안 보냄 / 닫으면 사진·표시를 모두 비움 ---
        await pg.click('#fcRxP [data-r=ton]');await pg.wait_for_timeout(200)
        n2=len(SRV['puts']);await pg.evaluate("()=>rxtSave()");await pg.wait_for_timeout(200)
        ok('끄면 ✓/✗ 없어지고 저장도 안 보냄',await pg.evaluate("()=>document.querySelectorAll('#fcRxP .rxt-f').length")==0 and len(SRV['puts'])==n2)
        await pg.click('#fcRxP [data-r=ton]');await pg.wait_for_timeout(200)
        await pg.evaluate(READ)
        ok('확인 창(팝업)이 한 번도 안 뜸',dlg==[],dlg)
        cl=await pg.evaluate("()=>{window.__c=RXSC.tc;rxsReset();return {tc:!!RXSC.tc,fb:!!RXSC.fb,ct:!!RXSC.ct,w:window.__c&&window.__c.width}}")
        ok('닫으면(rxsReset) 잘라낸 사진·표시·글자를 비움(그림 크기 1로)',cl=={'tc':False,'fb':False,'ct':False,'w':1},cl)
        print('\n'.join(LOG));print('errors',errs);await b.close()
asyncio.run(main())
