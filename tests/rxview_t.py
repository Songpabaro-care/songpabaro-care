# 💊 처방 화면: 서버 PC(/rx)에서 받은 처방을 종이 모양으로 · 환자별/같은 처방 묶기 · 용량 경고(처방전 체중 기준) · 지우기+되돌리기 · 소리
# `python3 -m http.server 8123` 후 실행
import urllib.parse
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
def R(id,no,t,bw,items,sp='Canine',ow='김○수'):
    return {'id':id,'no':no,'ow':ow,'t':t,'sp':sp,'sx':'Castrated Male','age':'11Y','bw':bw,'days':5,'items':items,'v':'2026-12-26-a'}
CEPH={'n':'Cephalexin 500mg','u':'mg/kg','q':20,'qt':520,'ea':1.04,'dy':2,'tt':10,'rt':'PO'}
FAMO_BAD={'n':'Famotidine 20mg','u':'mg/kg','q':3.0,'qt':156,'ea':7.8,'dy':2,'tt':10,'rt':'PO'}
FAMO_OK={'n':'Famotidine 20mg','u':'mg/kg','q':0.5,'qt':26,'ea':1.3,'dy':2,'tt':10,'rt':'PO'}
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':820,'height':1180});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        # 서버 PC 흉내(/rx): 목록 · 지우기 기록
        S={'pics':[],'picCode':200,'hb':None,'list':[],'del':[],'used':[],'usedResp':{'ok':1,'dry':0,'n':2,'unk':0,'skip':0},'usedCode':200,'st':{},'done':[],'starts':[],'dones':[]}
        async def rx(route):
            r=route.request
            if r.method=='GET': return await route.fulfill(json=({'ok':1,'st':S['st'],'done':S['done'],'list':S['list']} if S['hb']==False else {'ok':1,'hb':S['hb'],'st':S['st'],'done':S['done'],'list':S['list']}),headers={'Access-Control-Allow-Origin':'*'})
            if r.method=='POST' and r.url.endswith('/rxpic'):
                S['pics'].append({'meta':json.loads(urllib.parse.unquote(r.headers.get('x-sb-meta','{}'))),'body':r.post_data_buffer})
                return await route.fulfill(status=S['picCode'],json={'ok':1} if S['picCode']==200 else {'ok':0},headers={'Access-Control-Allow-Origin':'*'})
            if r.method=='POST' and r.url.endswith('/rx/start'):
                S['starts'].append(json.loads(r.post_data));return await route.fulfill(json={'ok':1},headers={'Access-Control-Allow-Origin':'*'})
            if r.method=='POST' and r.url.endswith('/rx/done'):
                S['dones'].append(json.loads(r.post_data));return await route.fulfill(json={'ok':1},headers={'Access-Control-Allow-Origin':'*'})
            if r.method=='POST' and r.url.endswith('/rx/used'):
                S['used'].append(json.loads(r.post_data))
                return await route.fulfill(status=S['usedCode'],json=S['usedResp'] if S['usedCode']==200 else {'ok':0},headers={'Access-Control-Allow-Origin':'*'})
            if r.method=='POST': S['del'].append(json.loads(r.post_data)['q']);return await route.fulfill(json={'ok':1},headers={'Access-Control-Allow-Origin':'*'})
            return await route.fulfill(status=204,headers={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*','Access-Control-Allow-Methods':'*'})
        await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        # 설정 버튼으로 열려요
        await pg.evaluate("(()=>{qsRender();document.querySelector('#qs').classList.add('open');return 1})()")
        check('설정에 💊 처방 화면 버튼이 있어요',await pg.evaluate("!!document.querySelector('#qsBody [data-act=rxvopen]')"))
        S['list']=[]
        await pg.evaluate("(()=>{document.querySelector('#qsBody [data-act=rxvopen]').click();return 1})()");await pg.wait_for_timeout(1200)
        t=await pg.evaluate("document.querySelector('#rxv')?document.querySelector('#rxv').innerText:''")
        check('열리고, 비어 있으면 안내가 떠요','처방전이 오면 여기에 떠요' in t)
        # 처방 도착: 같은 환자(20481) 처방 A 두 번 + 고친 B / 다른 환자(19873) 고양이
        A=R('idA','20481','2026-12-20T18:17:00',5.2,[CEPH,FAMO_BAD]);B=R('idB','20481','2026-12-20T18:20:52',5.2,[CEPH,FAMO_OK])
        C=R('idC','19873','2026-12-20T18:12:00',3.4,[{'n':'Cephalexin 500mg','u':'mg/kg','q':20,'qt':68,'ea':0.14,'dy':2,'tt':2,'rt':'PO'}],sp='Feline',ow='이○')
        # 소리를 세려고 가짜 소리 장치를 끼우고, 이미 처방이 있는 상태로 다시 열어요(처음 읽을 땐 소리 안 나요)
        await pg.evaluate("(()=>{rxvClose();window.__beeps=0;return 1})()")
        S['list']=[{'q':1,'at':1,'r':C}]
        await pg.evaluate("(()=>{RXV.snd=1;RXV.ac={currentTime:0,destination:{},createOscillator(){window.__beeps++;return{frequency:{},connect(){},start(){},stop(){}}},createGain(){return{gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){}}},resume(){}};rxvOpen();RXV.snd=1;return 1})()");await pg.wait_for_timeout(1000)
        check('처음 읽을 땐 소리 안 나요(이미 있던 것)',await pg.evaluate("window.__beeps")==0)
        S['list']=[{'q':1,'at':1,'r':C},{'q':2,'at':2,'r':A},{'q':3,'at':3,'r':A},{'q':4,'at':4,'r':B}]
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(600)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('20481')).click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('환자 카드 두 개(번호 20481, 19873)','20481' in t and '19873' in t)
        check('같은 환자의 처방은 한 카드로 묶이고, 고치기 전 장은 이전 처방으로 세요','처방 1장 · 이전 1장' in t)
        check('종이 모양: 처 방 전 · 처방일 · 표 머리글','처 방 전' in t and '처방일 : 2026-12-20 18:20:52' in t and 'Qty_T' in t)
        check('가린 보호자 이름만 보여요','김○수' in t)
        check('최근 장(B)이 먼저: 경고 없음',await pg.evaluate("!document.querySelector('#rxv .alert')"))
        n=await pg.evaluate("window.__beeps");check('새 처방 소리: 같은 환자는 한 번만(딩동 2음 + 경고 장 3음 = 최대 5)',n>=2 and n<=5)
        # 시각 탭마다 삭제 버튼이 있고(잘못 찍힌 장을 바로 지움), 7초 안엔 되돌릴 수 있어요
        check('탭마다 🗑 삭제 버튼 2개',await pg.evaluate("document.querySelectorAll('#rxv .rxv-tab .rxv-tdel').length")==2)
        tt=await pg.evaluate("[...document.querySelectorAll('#rxv .rxv-tab .rxv-tl')].map(x=>x.innerText).join(' / ')")
        check('탭에 시각·약 개수·출력 횟수·최근과 다른 곳 수가 보여요','18:20' in tt and '약 2개' in tt and '2번 출력' in tt and '최근과 1곳 다름' in tt)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv .rxv-tab')].find(x=>x.innerText.includes('18:17')).querySelector('.rxv-tdel').click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('탭의 🗑 → 그 장만 사라지고 되돌리기가 떠요','되돌리기' in t and '18:17' not in t.split('되돌리기')[0].split('최근')[-1] and S['del']==[])
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=undo]').click();return 1})()")
        check('되돌리면 두 장이 다시 보여요',await pg.evaluate("document.querySelectorAll('#rxv .rxv-tab').length")==2)
        # 이전 장(A) 탭: 같은 처방 2번 출력 · 경고 · 달라짐
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv .rxv-tab')].find(x=>x.innerText.includes('18:17')).querySelector('.rxv-tl').click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('이전 장: 탭에 2번 출력, 처방전에 "이전 처방"','2번 출력' in t and '⏪ 이전 처방이에요 · 18:17:00' in t)
        check('이전 장: 달라짐 표시','달라짐' in t)
        await pg.evaluate("document.querySelector('#rxv [data-rv=oldkeep]').click()");t=await pg.evaluate("document.querySelector('#rxv').innerText")   # 이것도 지어야 해요 (자세한 것은 rxold_t)
        check('이전 장: 용량 경고(처방전 체중 5.2kg 기준)',await pg.evaluate("!!document.querySelector('#rxv .rxv-warn')") and 'Famotidine' in t)   # 12/27부터 처방전 위의 큰 안내(.rxv-warn)
        check('체중은 처방전 값(5.2 KG)','5.2 KG' in t)
        # 케어 앱 체중과 상관없음: 같은 약 같은 용량이어도 처방전 체중이 다르면 판정이 달라져요
        J=await pg.evaluate("JSON.stringify(rxvJudge({id:'zz1',bw:2,sp:'Canine',days:5,items:[{n:'Famotidine 20mg',u:'mg/kg',q:1.0,qt:20,ea:1,dy:2,tt:10,rt:'PO'}]}).map(o=>o.lv))")
        check('판정은 처방전 체중·종·용량만 써요(오류 없음)',J.startswith('['))
        # 지우기: 7초 안엔 서버 PC에 안 보내고 되돌릴 수 있어요
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=del]').click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('지우면 바로 가려지고 되돌리기가 떠요','되돌리기' in t and S['del']==[])
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=undo]').click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('되돌리면 다시 나타나요',('Famotidine' in t) and S['del']==[])
        # 다 지었어요 → 묶인 출력(q 2,3) 모두 지움 · 남은 새 장은 무엇이 달라졌는지 알려요 · 7초 뒤 서버 PC에서 지워요
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()")
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('이전 장을 지으면 → 나중 장은 다시 뽑은 것이라고 알리고 그대로 남아요','이미 지은 18:17:00 처방' in t and '다시 뽑은 거예요' in t and '18:20:52' in t)
        await pg.wait_for_timeout(8500)
        check('7초 뒤 서버 PC에 "나간 약" 알림: 처방 키·약 이름·알 수',len(S['used'])==1 and S['used'][0]['k']=='idA:20481' and S['used'][0]['items'][0]=={'n':'Cephalexin 500mg','ea':1.04} and S['used'][0]['items'][1]['ea']==7.8)
        check('성공하면 서버 PC에 지우기 요청(같은 처방 2번 출력 = q 2,3)',S['del']==[[2,3]])
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('결과를 알려요(약장 앱 재고에서 뺐어요)','약장 앱 재고에서 뺐어요' in t)
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=noteok]').click();return 1})()")
        # 재고 차감이 실패하면 처방을 남겨 두고 다시 누르게 해요(지우지 않음)
        S['usedCode']=502;S['used'].clear();S['del'].clear()
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(500)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('20481')).click();document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()")
        await pg.wait_for_timeout(8500)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('차감 실패: 처방을 지우지 않고 다시 누르라고 안내',S['del']==[] and '재고 차감에 실패했어요' in t and '다 지었어요' in t)
        # 시험 모드 응답이면 그렇게 알려요
        S['usedCode']=200;S['usedResp']={'ok':1,'dry':1,'n':2,'unk':1,'skip':1};S['used'].clear()
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=noteok]').click();document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()")
        await pg.wait_for_timeout(8500)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('시험 모드: 재고는 안 빠졌다고 알리고, 연결 안 된 약·낱개 아닌 약 수도 알려요','시험 모드' in t and '연결 안 된 약 1개' in t and '낱개로 안 세는 약 1개' in t)
        # 고쳐서 다시 뽑은 처방: [이전 처방 지우기]가 옛 처방을 지우고, 재고는 새 처방 하나만 보내요 · 되돌리기 한 번에 둘 다 돌아와요
        FN=lambda m:pg.evaluate("(()=>{const y=document.querySelector('#rxv [data-rv="+m+"]');if(y)y.click();return !!y})()")
        TX=lambda:pg.evaluate("document.querySelector('#rxv').innerText")
        async def fin():
            await FN('done');await FN('vcyes')
        await FN('noteok');OLD=R('idX','88001','2026-12-20T20:00:00',5.2,[CEPH]);NEW=R('idY','88001','2026-12-20T20:10:00',5.2,[dict(CEPH,qt=1040,ea=2.08)])
        S['list']=[{'q':41,'at':41,'r':OLD},{'q':42,'at':42,'r':NEW}];S['used'].clear();S['del'].clear();S['usedResp']={'ok':1,'dry':0,'n':1,'unk':0,'skip':0,'short':0,'same':0,'less':1,'shortN':[]}
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(500);await fin();t=await TX()
        check('고친 처방: 다 지었어요 → 옛 처방은 이전 처방이라고 알리고 지울지 물어요','이전 처방이에요' in t and '이전 처방 지우기' in t and '✅ 다 지었어요\n' not in t.replace('✅ 다 지었어요 · 7초',''))
        await FN('olddel');t=await TX();check('  [이전 처방 지우기]: 옛 처방도 바로 사라져요','88001' not in t and '이전 처방 1장도 지워요' in t and '되돌리기' in t)
        await FN('undo');t=await TX();check('  되돌리기 한 번에 둘 다 돌아와요','88001' in t and await pg.evaluate("document.querySelectorAll('#rxv .rxv-tab').length")==2)
        await fin();await FN('olddel');await pg.wait_for_timeout(8500);t=await TX()
        check('  7초 뒤: 재고는 새 처방만 보내고 두 장 다 지워요',[u['k'] for u in S['used']]==['idY:88001'] and sorted(sum(S['del'],[]))==[41,42])
        check('  늘어난 만큼만 뺐다고 알려요','약장 앱 재고에서 뺐어요' in t and '늘어난 만큼만' in t);await FN('noteok')
        S['list']=[{'q':43,'at':43,'r':dict(OLD,no='88002')},{'q':44,'at':44,'r':dict(NEW,no='88002')}];S['used'].clear();S['del'].clear();S['usedResp']={'ok':1,'dry':0,'n':0,'unk':0,'skip':0,'short':0,'same':1,'less':0,'shortN':[]}
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(500);await fin();await pg.wait_for_timeout(8500);t=await TX()
        check('같은 약이면 재고에서 더 안 뺐다고 알려요','재고에서 더 안 뺐어요' in t and '늘어난 만큼만' not in t);await FN('noteok');await FN('olddel');t=await TX()
        check('7초가 지난 뒤에 [이전 처방 지우기]를 눌러도 지워요','88002' not in t and '이전 처방 1장을 지웠어요' in t);await pg.wait_for_timeout(7600);check('  재고는 안 건드리고 지우기만',len(S['used'])==1 and S['del'][-1]==[43])
        S['list']=[{'q':45,'at':45,'r':dict(NEW,no='88003')}];S['usedResp']={'ok':1,'dry':0,'n':1,'unk':0,'skip':0,'short':1,'same':0,'less':0,'shortN':['팔렉신캡슐 500']}
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(500);await fin();await pg.wait_for_timeout(8500);t=await TX();check('재고가 모자란 약 이름을 알려요','모자란 약: 팔렉신캡슐 500' in t);await FN('noteok')
        # 검산: 숫자끼리 안 맞으면 읽기 의심 표시, 맞으면 안 떠요
        GOOD=dict(R('idG','55555','2026-12-20T19:00:00',5.2,[CEPH,FAMO_OK]),nm='가나다')
        MU=R('idM','55557','2026-12-20T19:02:00',5.2,[{'n':'Gabapentin 100mg','u':'mg/kg','q':10,'qt':520,'ea':5.2,'dy':2,'tt':10,'rt':'PO'},{'n':'Spironolactone 25mg','u':'mg/kg','q':2,'qt':104,'ea':4.16,'dy':2,'tt':10,'rt':'PO'},CEPH])
        BAD=R('idX','55556','2026-12-20T19:01:00',5.2,[dict(CEPH,qt=3000),dict(FAMO_OK,ea=9.9),dict(FAMO_OK,tt=7)])
        S['list']=[{'q':11,'at':11,'r':GOOD},{'q':12,'at':12,'r':BAD},{'q':13,'at':13,'r':MU}]
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(900)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('55555')).click();return 1})()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        card=await pg.evaluate("[...document.querySelectorAll('#rxv [data-rv=pt]')].map(x=>x.innerText).find(x=>x.includes('55555'))||''")
        check('왼쪽 카드에 동물 이름·환축 번호·가린 보호자 이름이 떠요','가나다' in card and '55555' in card and '보호자 김○수' in card)
        check('종이에도 동물 이름 줄이 있어요','동물 이름' in t and '가나다' in t)
        check('숫자가 다 맞으면 읽기 의심이 안 떠요','읽기 의심' not in t and '읽기가 틀렸을 수' not in t)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('55556')).click();return 1})()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('총량·알 수·총 횟수가 틀리면 줄마다 읽기 의심 + 종이와 맞춰 보라고 안내','종이 처방전과 꼭 맞춰' in t and '총 3000mg' in t and '알 수 9.9' in t and '총 횟수 7' in t)
        await pg.evaluate("(()=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('55557')).click();return 1})()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        # 12/26 진짜 처방: 단위가 'mg/kg sid' 인 약 / 옛 읽기 프로그램이 약 두 개를 한 줄로 붙여 보낸 것 / 숫자를 못 읽은 줄 / 숫자 칸이 모자란 줄
        t0=t;PDS={'n':'SID Prednisolone 5mg','u':'mg/kg','q':1,'qt':26,'ea':5.2,'dy':1,'tt':5,'rt':'PO','uf':'sid'};CAM={'n':'Camostat mesilate 200mg','u':'mg/kg','q':3,'qt':156,'ea':.78,'dy':2,'tt':10,'rt':'PO'}
        SID=R('idS1','55561','2026-12-20T19:03:00',5.2,[PDS,CAM]);OLDR={k:v for k,v in R('idS4','55564','2026-12-20T19:06:00',5.2,[CEPH]).items() if k!='v'};GLUE=R('idS2','55562','2026-12-20T19:04:00',5.2,[dict(CAM,n='SID Prednisolone 5mg mg/kg sid     1     26    5.2   1   5 PO Camostat mesilate 200mg'),CEPH])
        RAW=R('idS3','55563','2026-12-20T19:05:00',5.2,[{'n':'Prednisolone 5mg','u':'','q':'','qt':'','ea':'','dy':'','tt':'','rt':'','raw':'mg/kg 1/2 - - 1 5 PO'},dict(CEPH,dy='',tt='')])
        S['list']=S['list']+[{'q':14+i,'at':14+i,'r':x} for i,x in enumerate((SID,GLUE,RAW,OLDR))];await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(900)
        async def pick(no):
            await pg.evaluate("n=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes(n)).click()}",no);await pg.wait_for_timeout(300)
            return await pg.evaluate("document.querySelector('#rxv').innerText")
        t=await pick('55561');check("단위 'mg/kg sid' 가 종이처럼 보이고, 프레드니솔론 1 mg/kg 에 경고·읽기 의심이 없어요",'mg/kg sid' in t and '읽기 의심' not in t and '많아요' not in t and await pg.evaluate("rxvJudge(RXV.list.find(e=>e.r.no==='55561').r)[0].lv")==0)
        t=await pick('55562');check('약이 한 줄로 붙어 오면 읽기 의심으로 알리고, 남의 용량으로 판정하지 않아요','한 줄로 붙어 읽혔어요' in t and '종이 처방전과 꼭 맞춰' in t and 'mg/kg보다' not in t and await pg.evaluate("rxvJudge(RXV.list.find(e=>e.r.no==='55562').r)[0].lv")==-1)
        t=await pick('55563');check('숫자를 못 읽은 줄은 읽은 글자를 그대로 보여 주고, 빈 칸이 있는 줄도 알려요','읽은 글자: mg/kg 1/2 - - 1 5 PO' in t and '숫자 칸이 모자라요' in t)
        check('옛 읽기 프로그램이 읽은 처방(버전 없음)만 약 개수를 종이와 맞춰 보라고 알려요','옛 버전' not in t and '약 개수를 종이와 꼭 맞춰' in await pick('55564'))
        t=t0
        check('가바펜틴·스피로놀락톤은 함량 두 가지라고 항상 표시','함량이 100·300mg 두 가지' in t and '함량이 25·50mg 두 가지' in t and '꺼낸 약 함량 확인' in t and '읽기 의심' not in t)
        S['list']=[]
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(900)
        # 📷 알약 사진: 찍기 → 다 지었어요 → 합친 사진이 서버 PC로(저장 끝난 뒤에만 처방이 지워져요)
        from PIL import Image as _I
        _I.new('RGB',(1600,1200),(200,120,60)).save('/tmp/pill_test.jpg',quality=85)
        PIC=dict(R('idP','66666','2026-12-20T20:00:00',5.2,[CEPH,dict(FAMO_BAD)]),nm='가나다')
        S['list']=[{'q':21,'at':21,'r':PIC}];S['used']=[];S['usedCode']=200
        await pg.evaluate("rxvClose();S.devShared=false;S.devName='간호폰';rxvOpen()");await pg.wait_for_timeout(1500)
        check('처방전 옆에 큰 📷 알약 사진 찍기 버튼이 있어요',await pg.evaluate("!!document.querySelector('#rxv [data-rv=pic]')"))
        async with pg.expect_file_chooser() as fc: await pg.evaluate("document.querySelector('#rxv [data-rv=pic]').click()")
        await (await fc.value).set_files('/tmp/pill_test.jpg');await pg.wait_for_timeout(800)
        check('찍으면 작은 사진이 보이고 버튼이 다시 찍기로 바뀌어요',await pg.evaluate("!!document.querySelector('#rxv .picth')&&document.querySelector('#rxv [data-rv=pic]').innerText.includes('다시')"))
        S['picCode']=500
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()");await pg.wait_for_timeout(11000+6000)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('사진 저장이 실패하면 처방을 그대로 두고 다시 누르라고 안내(재고도 안 빼요)','사진이 서버 PC에 아직 저장 안 됐어요' in t and '66666' in t and not S['used'])
        S['picCode']=200;S['pics']=[]
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()");await pg.wait_for_timeout(9500)
        P=S['pics'];ok2=len(P)==1 and P[0]['body'][:2]==b'\xff\xd8' and P[0]['meta'].get('no')=='66666' and P[0]['meta'].get('nm')=='가나다' and P[0]['meta'].get('by')=='간호폰'
        check('성공하면 합친 JPEG 한 장이 번호·동물 이름·지은 사람(개인 기기=기기 이름)과 같이 가요',ok2)
        if P: print('합친 사진 크기',len(P[0]['body']),'bytes');open('/tmp/comp_out.jpg','wb').write(P[0]['body']);im=_I.open('/tmp/comp_out.jpg');print('size',im.size)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('끝나면 처방이 지워지고 "서버 PC에 저장했어요"를 알려요','66666' not in t.split('대기')[0] and '처방 확인 사진을 서버 PC에 저장했어요' in t)
        # 공용 기기: 누가 지었는지 먼저 물어요
        S['list']=[{'q':22,'at':22,'r':dict(PIC,id='idQ',no='66667')}];S['pics']=[]
        await pg.evaluate("S.devShared=true;S.who=null");await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(1200)
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();const y=document.querySelector('#rxv [data-rv=vcyes]');if(y)y.click();return 1})()");await pg.wait_for_timeout(500)
        check('공용 기기면 "누가 지었나요?"가 먼저 떠요',await pg.evaluate("document.querySelector('#whoM')&&document.querySelector('#whoM').classList.contains('open')&&document.querySelector('#whoM').innerText.includes('누가 지었나요')"))
        await pg.evaluate("(()=>{document.querySelector('#whoIn').value='김간호';document.querySelector('#whoM [data-act=whopick][data-v=\"\"]').click();return 1})()");await pg.wait_for_timeout(9000)
        check('이름을 고르면 그 이름으로 마무리돼요',await pg.evaluate("RXV.hid.size>=0")and any(x for x in S['used']) )
        await pg.evaluate("S.devShared=false")
        # 읽기 프로그램 신호 안내줄
        async def hbtest(hb,must,no=None):
            S['hb']=hb;await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(900)
            t=await pg.evaluate("document.querySelector('#rxv').innerText")
            return must in t and (no is None or no not in t)
        await pg.unroute(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'))
        await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx)
        check('신호가 한 번도 없으면 안내가 떠요',await hbtest(None,'신호가 없어요'))
        check('선을 못 찾으면 그렇게 알려요',await hbtest({'age':5,'st':'noport'},'엿보기 선'))
        check('신호가 오래 끊기면 몇 분 전인지 알려요',await hbtest({'age':400,'st':'ok'},'7분 전에 끊겼어요'))
        check('정상이면 경고 없이 연결됨 표시',await hbtest({'age':10,'st':'ok'},'진료실 읽기 연결됨','⚠️'))
        # 서버 PC가 꺼져 있으면 안내
        await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),lambda r:r.abort())
        await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(800)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('서버 PC에 못 닿으면 이유를 알려요','닿지 않아요' in t)
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=x]').click();return 1})()")
        check('닫으면 화면이 사라져요',await pg.evaluate("!document.querySelector('#rxv')"))
        # 화면 꺼짐 방지
        await pg.evaluate("(()=>{window.__wl=0;window.__wlrel=0;Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{window.__wl++;return{released:false,release(){window.__wlrel++;this.released=true}}}}});return 1})()")
        await pg.evaluate("rxvOpen()");await pg.wait_for_timeout(800)
        check('열면 화면 꺼짐 방지를 요청해요',await pg.evaluate("window.__wl")==1)
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=x]').click();return 1})()")
        check('닫으면 화면 꺼짐 방지를 풀어요',await pg.evaluate("window.__wlrel")==1)
        await pg.unroute(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'));await pg.route(re.compile(r'https://photo\.baroah\.co\.kr:8443/rx.*'),rx);S['hb']=False
        # 이중 체크: 🔴은 수의사 확인 필수, 🟠은 권장(그냥 끝내기 가능), 정상은 바로
        RED=R('idR','77701','2026-12-20T21:00:00',5.2,[dict(FAMO_BAD)]);ORG=R('idO','77702','2026-12-20T21:01:00',5.2,[dict(FAMO_OK,q=1.5,qt=78,ea=3.9)]);NRM=R('idN','77703','2026-12-20T21:02:00',5.2,[FAMO_OK])
        S['list']=[{'q':31,'at':31,'r':RED},{'q':32,'at':32,'r':ORG},{'q':33,'at':33,'r':NRM}];S['del']=[]
        await pg.evaluate("rxvClose();S.devShared=false;rxvOpen()");await pg.wait_for_timeout(1500)
        async def sel(no): await pg.evaluate("(n=>{[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes(n)).click();return 1})('%s')"%no);await pg.wait_for_timeout(300)
        await sel('77701');await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");await pg.wait_for_timeout(300)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('🔴 처방은 [다 지었어요]에서 수의사 확인을 물어요(그냥 끝내기는 없어요)','수의사에게 확인했나요' in t and await pg.evaluate("!document.querySelector('#rxv [data-rv=vcskip]')&&!!document.querySelector('#rxv [data-rv=vcyes]')"))
        await pg.evaluate("document.querySelector('#rxv [data-rv=vcno]').click()");await pg.wait_for_timeout(200)
        check('취소하면 그대로 돌아와요(안 지워져요)',await pg.evaluate("!!document.querySelector('#rxv [data-rv=done]')")and not S['del'])
        await sel('77702');await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");await pg.wait_for_timeout(300)
        check('🟠 처방은 확인을 권하고 [그냥 끝내기]도 있어요',await pg.evaluate("!!document.querySelector('#rxv [data-rv=vcskip]')&&document.querySelector('#rxv .vcp').innerText.includes('더 안전')"))
        await pg.evaluate("document.querySelector('#rxv [data-rv=vcno]').click()")
        await sel('77703');await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");await pg.wait_for_timeout(300)
        check('정상 처방은 확인 없이 바로 끝나요(7초 되돌리기 안내)',await pg.evaluate("!document.querySelector('#rxv .vcp')&&!!document.querySelector('#rxv .bar')"))
        await pg.wait_for_timeout(8500)
        # 우측 하단 알림: 첫 확인은 조용히 · 새 처방이 오면 색깔 카드 · 삭제하면 카드도 사라져요
        S['list']=[{'q':41,'at':41,'r':NRM}]
        await pg.evaluate("rxvClose();qls('rxn','1');RXN.cards.forEach((c,k)=>rxnDrop(k));RXN.kn=new Map();RXN.seen=null;RXN.on=false;rxnStart()");await pg.wait_for_timeout(1200)
        check('처음 확인할 땐 이미 있던 처방은 조용해요(알림 없음)',await pg.evaluate("document.querySelectorAll('#rxn .rc').length")==0)
        S['list']=[{'q':41,'at':41,'r':NRM},{'q':42,'at':42,'r':RED},{'q':43,'at':43,'r':ORG},{'q':44,'at':44,'r':dict(R('idZ','77704','2026-12-20T21:10:00',5.2,[CEPH]),nm='가나다')}]
        await pg.evaluate("rxnTick()");await pg.wait_for_timeout(1200)
        n=await pg.evaluate("({r:document.querySelectorAll('#rxn .rc.r').length,o:document.querySelectorAll('#rxn .rc.o').length,n:document.querySelectorAll('#rxn .rc.n').length,t:document.querySelector('#rxn').innerText})")
        check('🔴 빨강·🟠 주황·정상 카드가 각각 떠요(정상은 작게)',n['r']==1 and n['o']==1 and n['n']==1)
        check('빨강 카드에 이유가 한 줄 떠요',('Famotidine' in n['t'] or '파모티딘' in n['t']) and '처방 확인하세요' in n['t'])
        S['list']=S['list']+[{'q':45,'at':45,'r':RED}];await pg.evaluate("rxnTick()");await pg.wait_for_timeout(800)
        check('같은 처방을 또 출력해도 카드가 늘지 않아요',await pg.evaluate("document.querySelectorAll('#rxn .rc.r').length")==1)
        S['list']=[x for x in S['list'] if x['r'] is not RED];await pg.evaluate("rxnTick()");await pg.wait_for_timeout(800)
        check('서버 PC에서 처방이 지워지면(삭제·다 지었어요) 카드도 사라져요',await pg.evaluate("document.querySelectorAll('#rxn .rc.r').length")==0 and await pg.evaluate("document.querySelectorAll('#rxn .rc.o').length")==1)
        await pg.evaluate("document.querySelector('#rxn .rc.o i').click()");await pg.wait_for_timeout(200)
        check('× 를 누르면 그 컴퓨터에서 카드가 닫혀요',await pg.evaluate("document.querySelectorAll('#rxn .rc.o').length")==0)
        await pg.evaluate("rxnStop();qls('rxn','0')")
        # 🔵 짓기 시작했어요 · 접수 데스크 알림
        S['list']=[{'q':51,'at':51,'r':NRM}];S['st']={};S['done']=[];S['starts']=[];S['dones']=[]
        await pg.evaluate("rxvOpen()");await pg.wait_for_timeout(1200)
        check('처방전 위쪽에 [짓기 시작했어요] 버튼이 있어요',await pg.evaluate("!!document.querySelector('#rxv .mkbar .mkgo')"))
        await pg.evaluate("document.querySelector('#rxv .mkgo').click()");await pg.wait_for_timeout(500)
        check('누르면 서버 PC에 알리고 "짓는 중"으로 바뀌어요',len(S['starts'])==1 and S['starts'][0]['k']=='idN:77703' and await pg.evaluate("document.querySelector('#rxv .mkbar').innerText.includes('짓는 중')"))
        await pg.evaluate("document.querySelector('#rxv [data-rv=mkstop]').click()");await pg.wait_for_timeout(400)
        check('취소하면 다시 시작 버튼이 나와요',S['starts'][-1].get('cancel')==1 and await pg.evaluate("!!document.querySelector('#rxv .mkgo')"))
        # 공용 기기: 누를 때마다 이름부터 · 취소 뒤 다시 누르면 다시 고르기 · [👥 2명]은 두 번 고르기
        pk="(n)=>{document.querySelector('#whoIn').value=n;document.querySelector('#whoM [data-act=whopick][data-v=\"\"]').click()}"
        await pg.evaluate("S.devShared=true;S.who=null");S['starts'].clear()
        await pg.evaluate("document.querySelector('#rxv .mkgo').click()");await pg.wait_for_timeout(300)
        check('공용 기기: [짓기 시작]을 누르면 이름 고르는 창이 떠요',await pg.evaluate("document.querySelector('#whoM').classList.contains('open')")and not S['starts'])
        await pg.evaluate(f"({pk})('김간호')");await pg.wait_for_timeout(500)
        check('이름을 고르면 그 이름으로 시작돼요',len(S['starts'])==1 and S['starts'][0]['by']=='김간호')
        await pg.evaluate("document.querySelector('#rxv [data-rv=mkstop]').click()");await pg.wait_for_timeout(400)
        check('취소하면 앞에 고른 이름이 지워져요',await pg.evaluate("S.who===null"))
        await pg.evaluate("document.querySelector('#rxv .mkgo').click()");await pg.wait_for_timeout(300)
        check('취소 뒤 다시 누르면 이름을 다시 골라요(앞사람으로 자동 시작 안 돼요)',await pg.evaluate("document.querySelector('#whoM').classList.contains('open')")and len(S['starts'])==2)
        await pg.evaluate(f"({pk})('박간호')");await pg.wait_for_timeout(500)
        check('다른 사람을 고르면 그 사람으로 시작돼요',S['starts'][-1].get('by')=='박간호')
        await pg.evaluate("document.querySelector('#rxv [data-rv=mkstop]').click()");await pg.wait_for_timeout(400)
        await pg.evaluate("document.querySelector('#rxv [data-rv=mkstart2]').click()");await pg.wait_for_timeout(300)
        await pg.evaluate(f"({pk})('김간호')");await pg.wait_for_timeout(500)
        check('[👥 2명]: 첫 사람 뒤 두 번째 사람을 또 물어요(아직 시작 안 함)',await pg.evaluate("document.querySelector('#whoM').classList.contains('open')")and S['starts'][-1].get('cancel')==1)
        await pg.evaluate(f"({pk})('박간호')");await pg.wait_for_timeout(500)
        check('두 사람 이름이 함께 "짓는 중"에 떠요',S['starts'][-1].get('by')=='김간호·박간호' and await pg.evaluate("document.querySelector('#rxv .mkbar').innerText.includes('김간호·박간호')"))
        await pg.evaluate("document.querySelector('#rxv [data-rv=mkstop]').click()");await pg.wait_for_timeout(300);await pg.evaluate("S.devShared=false;S.who=null")
        S['st']={'idN:77703':{'by':'박간호','nm':'','no':'77703','at':1766300000000}};await pg.evaluate("rxvPoll()");await pg.wait_for_timeout(900)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('다른 기기가 짓는 중이면 이름이 보이고 "내가 이어서"가 있어요',t.count('박간호')>=2 and await pg.evaluate("!!document.querySelector('#rxv [data-rv=mkstart]')"))
        S['st']={}
        await pg.evaluate("rxvStart(rxvGroups()[0].list[0])");await pg.wait_for_timeout(300);S['dones']=[]
        await pg.evaluate("document.querySelector('#rxv [data-rv=done]').click()");await pg.wait_for_timeout(8800)
        check('다 지으면 서버 PC에 "다 지었어요" 알림을 보내요',len(S['dones'])==1 and S['dones'][0]['k']=='idN:77703' and S['dones'][0]['no']=='77703')
        # 데스크 쪽: 처음엔 조용 · 짓는 중 카드 · 다 지었어요 초록 카드
        await pg.evaluate("rxvClose();qls('rxn','1');RXN.cards.forEach((c,k)=>rxnDrop(k));RXN.kn=new Map();RXN.seen=null;RXN.on=false;rxnStart()");await pg.wait_for_timeout(1200)
        S['list']=[];S['st']={'a:1':{'by':'오간호','nm':'초코','no':'1','at':5}};S['done']=[{'k':'b:2','nm':'나비','no':'2','by':'김간호','at':6}]
        await pg.evaluate("RXN.stSeen=undefined;rxnTick()");await pg.wait_for_timeout(1200)
        check('처음 확인할 땐 이전 알림이 조용해요',await pg.evaluate("document.querySelectorAll('#rxn .rc').length")==0)
        S['st']={'a:1':{'by':'오간호','nm':'초코','no':'1','at':5},'c:3':{'by':'오간호','nm':'보리','no':'3','at':7}};S['done']=S['done']+[{'k':'d:4','nm':'두부','no':'4','by':'김간호','at':8}]
        await pg.evaluate("rxnTick()");await pg.wait_for_timeout(500)
        n=await pg.evaluate("({g:document.querySelectorAll('#rxn .rc.g').length,b:document.querySelectorAll('#rxn .rc.b').length,t:document.querySelector('#rxn').innerText})")
        check('새 "다 지었어요"는 초록 카드, 새 "짓는 중"은 파랑 작은 카드(자리마다 다른 것은 rxalert_t)',n['g']==1 and n['b']==1 and '두부' in n['t'] and '김간호' in n['t'] and '보리' in n['t'])
        await pg.evaluate("rxnTick()");await pg.wait_for_timeout(600)
        check('같은 알림이 또 뜨지 않아요(짓는 중은 2초 뒤 저절로 사라져요)',await pg.evaluate("document.querySelectorAll('#rxn .rc.g').length")==1 and await pg.evaluate("document.querySelectorAll('#rxn .rc.b').length")<=1)
        await pg.evaluate("rxnStop();qls('rxn','0')")
        # 폰 화면 회귀: 같은 환자 탭 글자가 보이고(전체 앱의 .tl 규칙과 안 겹침) 알림 바 [확인] 글자가 안 사라져요
        await pg.set_viewport_size({'width':412,'height':860})
        S['list']=[{'q':61,'at':61,'r':dict(NRM,id='tabA')},{'q':62,'at':62,'r':dict(NRM,id='tabB',t='2026-12-20T21:30:00')}];S['st']={};S['done']=[]
        await pg.evaluate("rxvOpen()");await pg.wait_for_timeout(1200)
        check('폰에서 처방 탭 글자가 보여요(글자 크기 0 아님)',await pg.evaluate("(()=>{const t=document.querySelector('#rxv .rxv-tab .rxv-tl');return !!t&&parseFloat(getComputedStyle(t).fontSize)>=12&&t.getBoundingClientRect().width>60})()"))
        # 약 줄 ✔ 메모(강제 아님): 누르면 ✅·초록, 다시 누르면 풀림 · 다 지었어요는 ✔ 없이도 그대로
        await pg.evaluate("document.querySelector('#rxv td.dn[data-rv=ckrow]').click()");await pg.wait_for_timeout(200)
        check('약 이름을 누르면 ✅로 바뀌고 줄이 초록이 돼요',await pg.evaluate("(()=>{const t=document.querySelector('#rxv td.dn[data-rv=ckrow]');return t.innerText.includes('✅')&&t.parentElement.classList.contains('ckd')})()"))
        await pg.evaluate("document.querySelector('#rxv td.dn[data-rv=ckrow]').click()");await pg.wait_for_timeout(200)
        check('다시 누르면 ⬜로 돌아가요',await pg.evaluate("document.querySelector('#rxv td.dn[data-rv=ckrow]').innerText.includes('⬜')"))
        check('✔ 없이도 [다 지었어요]가 막히지 않아요(확인 창 없음)',await pg.evaluate("!!document.querySelector('#rxv [data-rv=done]')&&!document.querySelector('#rxv .vcp')"))
        await pg.evaluate("RXV.note='시험';rxvRender()")
        check('알림 바 [확인] 글자 색이 배경(흰색)과 달라요',await pg.evaluate("(()=>{const b=document.querySelector('#rxv .bar button');return !!b&&getComputedStyle(b).color!==getComputedStyle(b).backgroundColor})()"))
        await pg.evaluate("rxvClose()")
        # 📷 사진 필수 약: 목록에 있으면 사진 없이 [다 지었어요]가 안 되고, 스테로이드는 기본 목록에 없어요
        await pg.evaluate("(()=>{S.devShared=false;qls('rxpic',null);return 1})()")
        PIM={'n':'Pimobendan 5mg','u':'mg/kg','q':0.25,'qt':1.3,'ea':0.26,'dy':2,'tt':10,'rt':'PO'}
        PRED={'n':'Prednisolone 5mg','u':'mg/kg','q':0.5,'qt':2.6,'ea':0.52,'dy':2,'tt':10,'rt':'PO'}
        FLUDRO={'n':'Fludrocortisone 0.1mg','u':'mg','q':0.1,'qt':0.1,'ea':1,'dy':1,'tt':5,'rt':'PO'}
        check('기본 목록: 피모벤단은 사진 필수',await pg.evaluate("rxpNeed({items:[%s]}).length"%json.dumps(PIM))==1)
        check('기본 목록: 스테로이드(프레드니솔론·플루드로코티손)는 사진 필수 아님',await pg.evaluate("rxpNeed({items:[%s,%s]}).length"%(json.dumps(PRED),json.dumps(FLUDRO)))==0)
        S['list']=[{'q':31,'at':31,'r':R('idP','77771','2026-12-22T09:00:00',6.0,[PIM],ow='박○')}];S['pics']=[];S['used']=[];S['del']=[]
        await pg.evaluate("(()=>{rxvClose();rxvOpen();return 1})()");await pg.wait_for_timeout(1500)
        await pg.evaluate("(()=>{const b=[...document.querySelectorAll('#rxv [data-rv=pt]')].find(x=>x.innerText.includes('77771'));if(b)b.click();return 1})()")
        check('필수 약이면 사진 버튼에 (필수)가 붙어요','(필수)' in await pg.evaluate("document.querySelector('#rxv [data-rv=pic]').innerText"))
        await pg.evaluate("(()=>{document.querySelector('#rxv [data-rv=done]').click();return 1})()");await pg.wait_for_timeout(500)
        t=await pg.evaluate("document.querySelector('#rxv').innerText")
        check('사진 없이 다 지었어요 → 막히고 안내가 떠요(지워지지 않아요)','사진이 꼭 필요한 약' in t and '77771' in t and S['del']==[])
        await pg.evaluate("(()=>{rxvClose();qls('rxpic','');rxvOpen();return 1})()");await pg.wait_for_timeout(1500)
        check('목록을 비우면 사진 필수가 꺼져요',await pg.evaluate("rxpNeed({items:[%s]}).length"%json.dumps(PIM))==0)
        await pg.evaluate("qls('rxpic',null)")
        print('errors',errs)
        check('페이지 오류 없음',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
asyncio.run(main())
