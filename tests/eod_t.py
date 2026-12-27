# 💉💊 EOD(이틀에 한 번): 주사·경구약 간격에 추가 · 다음 날짜(제때·다음 날 늦게·생략·되돌리기) · 간격 바꾸기 · 쉬는 날·어제 못 준 약 표시 · ✏ 고치기 · 퇴원 안내
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/eod_t.py  (시계는 2026-12-28 월 10:00 한국 시각으로 고정)
import json,re,asyncio,time,sys,datetime
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
KST=datetime.timezone(datetime.timedelta(hours=9));T=lambda d,h,m=0:int(datetime.datetime(2026,12,d,h,m,tzinfo=KST).timestamp()*1000)
def rx(n,d,c,f,r='IV'): return {"n":n,"d":d,"c":c,"f":f,"i":0,"r":r}
def tk(i,f,due,h=None,name=None):   # 덱사메타손 한 줄 · h=[(예정,실제로 준 시각)]
    ev={"EOD":48,"SID":24,"BID":12,"TID":8}[f]
    t={"id":i,"name":name or f"덱사메타손 IV 0.08mL (0.1mg/kg {f})","due":due,"every":ev,"c":T(20,9)}
    if not name: t["rx"]=rx("덱사메타손",.1,5,f)
    if h: t["h"]=[{"due":a,"t":b,"by":"박간호","lid":f"l{i}{k}"} for k,(a,b) in enumerate(h)];t["last"]={"t":h[-1][1],"by":"박간호"};t["n"]=len(h)
    return t
def pt(i,n,tasks,**k): return {"id":i,"name":n,"chartNo":i[1:],"species":"dog","breed":"비글","bw":"4","category":"입원","logs":[],"tasks":tasks,**k}
ok1=[(T(28,9),T(28,9,3))]   # 오늘 09시 것을 제때 줌
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{}})
ROOM={"care_patients":{
 "h1":pt("h1","초코",[]),
 "h2":pt("h2","나비",[tk("a","EOD",T(28,10)),tk("b","EOD",T(27,9)),tk("c","EOD",T(27,9)),tk("s","EOD",T(27,9)),tk("u","EOD",T(27,9)),tk("s2","EOD",T(26,8))]),
 "h3":pt("h3","두부",[tk("sid","SID",T(29,9),ok1),tk("bid","BID",T(28,20,30),[(T(28,9,30),T(28,9,31))]),tk("eod","EOD",T(30,9),ok1),tk("late","EOD",T(30,9),[(T(27,9),T(28,9,50))]),tk("rest","EOD",T(29,9),[(T(27,9),T(27,9,5))]),tk("new","EOD",T(29,9)),tk("new2","SID",T(28,11)),tk("one","SID",T(28,9),[(T(27,9),T(27,9,2))]),tk("rest2","EOD",T(29,8),[(T(27,8),T(27,8,5))]),
    {"id":"dr","name":"드레싱","due":T(28,15),"every":24,"c":T(20,9)}]),
 "h4":pt("h4","까미",[tk("rest","EOD",T(29,9),[(T(27,9),T(27,9,5))]),tk("miss","EOD",T(27,9),name="세레니아(마로피탄트) SC 0.4mL (1mg/kg EOD)"),tk("po","EOD",T(28,11),name="경구약 PO · 처방약 · 식후 (EOD)")]),
 "h5":pt("h5","해피",[tk("e","EOD",T(30,9),ok1),tk("d","SID",T(29,9),ok1),tk("n","EOD",T(30,9),ok1),tk("m","EOD",T(30,9),ok1),tk("x","SID",T(29,9),ok1),tk("y","EOD",T(30,9),ok1)]),
 "h6":pt("h6","보리",[tk("p1","EOD",T(30,9),ok1,name="경구약 PO · 처방약 · 가루약 1포 · 식후 (EOD)"),tk("p2","BID",T(28,20,30),name="경구약 PO · 유산균 (BID)")]),
 "h7":pt("h7","구름",[tk("only","EOD",T(30,9),ok1,name="경구약 PO (EOD)")],species="cat")}}
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        async def page(**kw):
            c=await b.new_context(timezone_id='Asia/Seoul',locale='ko-KR',**kw);g=await c.new_page();await g.clock.install(time='2026-12-28T01:00:00Z')
            g.on('pageerror',lambda e:errs.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.route(re.compile(r'^https://'),handle)
            await g.goto('http://localhost:8123/index.html',wait_until='domcontentloaded')
            if not DB['rooms']: await g.wait_for_timeout(1200);DB['rooms'][await g.evaluate("S.code")]=ROOM;await g.reload(wait_until='domcontentloaded')
            await g.wait_for_timeout(2500);return g
        pg=await page(viewport={'width':1280,'height':900});ev=pg.evaluate
        async def w(ms=300): await pg.wait_for_timeout(ms)
        TK=lambda h,i:ev("([h,i])=>{const t=find('care',h).tasks.find(t=>t.id===i);return {e:t.every,d:t.due,n:t.name,f:(t.rx||{}).f}}",[h,i])
        last=lambda h:ev("h=>{const t=find('care',h).tasks.slice(-1)[0];return {e:t.every,d:t.due,n:t.name,f:(t.rx||{}).f}}",h)
        toast=lambda:ev("document.querySelector('#toast').textContent")
        # ---- 1) 넣기: 약 고르기 창(주사·경구약) · 예전 방식(주사·경구약·담은 것 고치기) ----
        await ev("tkOpen('h1')");await w();await pg.click('.shadd td[data-act=shadd][data-k=drug]');await w()
        await ev("[...document.querySelectorAll('#dpM [data-act=dppick]')].find(b=>b.querySelector('b').textContent==='덱사메타손').click()");await w()
        fq=await ev("[...document.querySelectorAll('#dpM [data-act=dpfq]')].map(b=>b.textContent)");check('약 고르기 창 간격: SID BID TID EOD 1회 CRI',fq==['SID','BID','TID','EOD','1회','CRI'],fq)
        await pg.click('#dpM [data-act=dpfq][data-v=EOD]');await w();tx=await pg.inner_text('#dpM .dpd');check('EOD를 고르면 뜻과 "이틀에 한 번"이 보임','EOD = 이틀에 한 번' in tx and '10:00부터 이틀에 한 번' in tx,tx[-90:])
        await pg.click('#dpM [data-act=dpgo]');await w(500);t=await last('h1');check('주사 EOD → 48시간마다 · 이름에 EOD',t['e']==48 and t['f']=='EOD' and t['n'].endswith('(0.1mg/kg EOD)') and abs(t['d']-T(28,10))<120000,t)
        await pg.click('.shadd td[data-act=shadd][data-k=drug]');await w();await pg.click('#dpM [data-act=dppo][data-f=EOD]');await w(500);t=await last('h1');check('경구약 EOD 한 번에 넣기',t['e']==48 and t['n']=='경구약 PO (EOD)',t)
        await ev("S.hOpen={old:1};tkRender()");await w();await pg.click('#rxBox [data-act=posel]');await w();f2=await ev("[...document.querySelectorAll('#rxBox [data-k=fq]')].map(b=>b.textContent)");await pg.click('#rxBox [data-k=fq][data-v=EOD]');await w();tx=await pg.inner_text('#rxBox .rxp')
        check('예전 방식 경구약: SID BID TID EOD · 이름 미리보기도 EOD',f2==['SID','BID','TID','EOD'] and '→ 경구약 PO (EOD)' in tx and 'EOD = 이틀에 한 번' in tx,(f2,tx[-120:]))
        await pg.click('#rxBox [data-act=poput]');await w();c=await ev("S.cart.h1.map(x=>[x.every,x.name])");check('담은 경구약도 48시간',c==[[48,'경구약 PO (EOD)']],c)
        await ev("[...document.querySelectorAll('#rxBox [data-act=rxsel]')].find(b=>/파모티딘/.test(b.textContent)).click()");await w();await pg.click('#rxBox [data-act=rxfq][data-v=EOD]');await w();await pg.click('#rxBox [data-act=rxaddc]');await w()
        await ev("S.cartOpen=true;tkRender()");await w();tx=await pg.inner_text('#jCart');check('담은 것 목록에 EOD','EOD' in tx and '48시간마다' not in tx,tx[:120])
        await ev("S.cartEd=1;tkRender()");await w();bt=await ev("[...document.querySelectorAll('#jCart .carte [data-act=cartev]')].map(b=>b.textContent+(b.classList.contains('on')?'*':''))");check('담은 약 고치기: EOD가 골라져 있음','EOD*' in bt,bt)
        await pg.click('#jCart [data-act=cartev][data-v="24"]');await w();c=await ev("(x=>[x.every,x.name.slice(-5),x.x.f])(S.cart.h1[1])");await pg.click('#jCart [data-act=cartev][data-v="48"]');await w();c2=await ev("(x=>[x.every,x.name.slice(-5),x.x.f])(S.cart.h1[1])")
        check('담은 약의 간격을 바꾸면 이름 글자도 같이(1일→SID, EOD→EOD)',c==[24,' SID)','SID'] and c2==[48,' EOD)','EOD'],(c,c2))
        await ev("S.cart.h1.push({key:'t:드레싱',kind:'t',name:'드레싱',every:24,at:0});S.cartEd=2;tkRender()");await w();bt=await ev("[...document.querySelectorAll('#jCart .carte [data-act=cartev]')].map(b=>b.textContent)");check('드레싱 같은 일반 처치에는 EOD 단추 없음','EOD' not in bt and '1일' in bt,bt)
        await ev("S.cart.h1.pop();S.cartEd=null;tkRender();document.querySelector('#jCart .cartl')&&document.querySelector('#jCart [data-act=cartgo]').click()");await w(500);c=await ev("find('care','h1').tasks.slice(-2).map(t=>[t.every,t.name.slice(-5),(t.rx||{}).f||''])");check('확정 → 경구약·주사 둘 다 EOD로 걸림',c==[[48,'(EOD)',''],[48,' EOD)','EOD']],c)
        await ev("rxCfgOpen()");await w();n=await ev("[...document.querySelector('#rxRows select[data-rxf=f]').options].map(o=>o.text)");await ev("document.querySelectorAll('.mask.open').forEach(m=>m.classList.remove('open'))");check('⚙ 약물 설정의 기본 간격에도 EOD','EOD' in n,n)
        # ---- 2) 다음 날짜 ----
        r=await ev("L=>L.map(([a,b])=>(evBase(a,b)-a)/864e5)",[[T(27,9),T(27,9,5)],[T(27,9),T(27,21,30)],[T(27,9),T(28,8)],[T(27,9),T(28,22)],[T(27,9),T(29,10)],[T(27,23),T(28,0,30)],[T(27,0,30),T(26,23,50)]])
        check('준 날 세기: 제때 0 · 같은 날 밤 0 · 다음 날 아침 1 · 다음 날 밤 1 · 이틀 뒤 2 · 자정 넘겨 30분 0 · 미리 0',r==[0,0,1,1,2,0,0],r)
        await ev("tDone(find('care','h2'),'a')");await w();t=await TK('h2','a');tx=await toast();check('제때 완료 → 이틀 뒤 같은 시각 · 알림에 "모레"',t['d']==T(30,10) and '다음 모레 10:00' in tx,(t['d']-T(30,10),tx))
        await ev("tDone(find('care','h2'),'b',{noask:1})");await w();t=await TK('h2','b');check('하루 늦게(어제 09시 → 오늘 10시) → 오늘부터 이틀 뒤 09:00',t['d']==T(30,9),(t['d']-T(30,9))/36e5)
        await ev("tDone(find('care','h2'),'c')");await w(600);a=await TK('h2','c');la=await ev("[...document.querySelectorAll('.lthd')].map(e=>e.innerText).join(' ')");check('늦게 눌렀을 때 안내: 어제 것이면 "예정 12/27 09:00"','예정 12/27 09:00' in la,la);await ev("lateFix('due')");await w();t=await TK('h2','c');check('늦게 누른 것뿐이면 [제시간에 했어요] → 원래 날짜(내일)로',a['d']==T(30,9) and t['d']==T(29,9),(a['d'],t['d']))
        await ev("tDone(find('care','h2'),'s',{skip:true})");await w();t=await TK('h2','s');check('생략은 원래 날짜 그대로(어제에서 이틀 뒤 = 내일)',t['d']==T(29,9),t['d'])
        await ev("tDone(find('care','h2'),'s2',{skip:true})");await w();t=await TK('h2','s2');check('이틀 밀린 것(26일)을 생략해도 오늘 것(28일 08:00)은 안 건너뜀',t['d']==T(28,8),t['d'])
        await ev("(p=>{tDone(p,'u',{noask:1});const t=p.tasks.find(t=>t.id==='u');tUndo(p,t,t.h[0].due,t.h[0],1)})(find('care','h2'))");await w();t=await TK('h2','u');check('완료 취소 → 어제 09:00으로 돌아옴',t['d']==T(27,9),t['d'])
        # ---- 3) 현황판에서 간격 바꾸기 ----
        await ev("lateShut();$('#tk').classList.remove('open');qls('txgrid','1');scrOpen('tx')");await w(600);await ev("document.querySelector('td[data-act=txgsel][data-id=h3][data-k=d][data-i=\"22\"]').click()");await w(400);await ev("document.querySelector('.txgpr [data-act=txgmgt]').click()");await w(300)
        bt=await ev("[...document.querySelectorAll('.txgt')].map(e=>[e.querySelector('.txgtn').textContent.slice(0,3),!!e.querySelector('[data-act=txgev][data-v=\"48\"]')])");check('현황판 ⚙ 관리: 약에만 EOD 단추(드레싱에는 없음)',len(bt)==10 and all(x[1]==(x[0]!='드레싱') for x in bt),bt)
        async def tap(i,v): await ev("([i,v])=>document.querySelector(`[data-act=txgev][data-t=\"${i}\"][data-v=\"${v}\"]`).click()",[i,v]);await w(250);return await TK('h3',i)
        t=await tap('sid',48);tx=await toast();lg=await ev("find('care','h3').logs[0].text");check('오늘 SID로 준 약을 EOD로 → 내일이 아니라 모레 · 이름·용량 설정도 EOD',t['d']==T(30,9) and t['n'].endswith(' EOD)') and t['f']=='EOD' and '이틀에 한 번(EOD) · 다음 모레 09:00' in tx and '1일 → EOD' in lg,(t,tx,lg))
        t=await tap('bid',48);check('오늘 아침 BID로 준 약을 EOD로 → 모레 09:30',t['d']==T(30,9,30) and t['f']=='EOD',t)
        t=await tap('eod',24);tx=await toast();check('오늘 준 EOD를 매일로 → 내일 09:00(하루를 건너뛰지 않음) · 알림에 날짜',t['d']==T(29,9) and t['n'].endswith(' SID)') and t['f']=='SID' and '다음 내일 09:00' in tx,(t,tx))
        t=await tap('rest2',24);check('쉬는 날 오전 10시에 매일로 → 오늘 08:00이 늦음으로 남음(내일로 안 넘어감)',t['d']==T(28,8) and t['f']=='SID',t)
        t=await tap('late',24);check('어제 것을 방금 준 EOD를 매일로 → 내일(오늘 또 뜨지 않음)',t['d']==T(29,9),t)
        t=await tap('rest',12);check('쉬는 날 EOD를 BID로 → 오늘 09:30 칸부터',t['d']==T(28,9,30) and t['f']=='BID',t)
        t=await tap('new',24);check('아직 한 번도 안 준 약은 첫 시각 그대로',t['d']==T(29,9),t)
        t=await tap('new2',48);check('아직 한 번도 안 준 SID를 EOD로 → 오늘 첫 시각 그대로',t['d']==T(28,11) and t['e']==48,t)
        t=await tap('one',48);check('어제 준 SID를 EOD로 → 오늘은 쉬고 내일',t['d']==T(29,9),t)
        t=await tap('sid',6);check('EOD를 6시간마다로 → 이름에 EOD가 안 남음',t['e']==6 and '(0.1mg/kg q6h)' in t['n'] and await ev("fqN('q6h')")==4,t)
        # ---- 4) 쉬는 날 · 어제 못 준 약 보이기 ----
        await ev("scrClose&&scrClose();tkOpen('h4')");await w(500)
        rw=await ev("[...document.querySelectorAll('.sht tr')].filter(r=>r.querySelector('[data-act=shrow]')).map(r=>[r.querySelector('.shd').innerText.replace(/\\s+/g,' '),r.querySelectorAll('td.on').length,r.querySelectorAll('td.pin').length])")
        check('처치표: 쉬는 날 줄에 "다음 내일 09:00" · 빈 칸 · 어제 못 준 약은 맨 앞 빨간 칸',len(rw)==3 and '다음 내일 09:00' in rw[0][0] and rw[0][1:]==[0,0] and rw[1][2]==1 and rw[2][1]==1 and '다음' not in rw[2][0],rw)
        await ev("S.tkTab='do';S.tkSub='all';tkRender()");await w();G="[...document.querySelectorAll('#tkBody .gwrap')].slice(0,1).map(g=>[[...g.querySelectorAll('tbody tr')].map(r=>r.innerText.replace(/\\s+/g,' ').trim()),g.querySelectorAll('thead th').length])[0]"
        g=await ev(G);rs=await pg.inner_text('.grest');check('처치하기: 어제 못 준 약이 날짜와 함께 보임',g[0][0].startswith('12/27 09:00') and '!' in g[0][0] and g[1]==3,g);check('처치하기: 쉬는 약 한 줄','오늘은 쉬는 EOD 약' in rs and '덱사메타손' in rs and '다음 내일 09:00' in rs and '세레니아' not in rs,rs)
        await ev("S.tkDay=1;tkRender()");await w();g=await ev(G);check('내일 표: 쉬었던 약만(어제 못 준 약의 다음 날은 준 뒤에 정해짐)',g and len(g[0])==1 and g[0][0].startswith('09:00'),g);rs=await pg.inner_text('.grest');check('내일 표의 쉬는 줄: 오늘 줄 약은 "오늘 11:00" · 아직 못 준 약은 안 적음','처방약 오늘 11:00' in rs and '세레니아' not in rs,rs)
        await ev("tkOpen('h7');S.tkTab='do';S.tkSub='all';S.tkDay=1;tkRender()");await w();tx=await pg.inner_text('#tkBody');check('내일 걸린 것이 쉬는 EOD뿐이면 "걸린 처치가 없어요" 밑에 다음 날짜','이날은 걸린 처치가 없어요' in tx and re.search(r'내일은 쉬는 EOD 약 · 경구약( PO)? 다음 모레 09:00',tx),tx.replace('\n',' ')[-150:])
        await ev("tkOpen('h4');S.tkTab='do';S.tkSub='all';S.tkDay=-1;tkRender()");await w();g=await ev(G);check('어제 표: 준 약 ✓ · 못 준 약 !',len(g[0])==1 and '✓' in g[0][0] and '!' in g[0][0],g)
        await ev("S.tkDay=0;tkRender()");await w();await pg.click('#tkBody .gwrap [data-act=gcell][data-t=miss]');await w(600);t=await TK('h4','miss');g=await ev(G);tx=await pg.inner_text('#tkBody')
        check('어제 못 준 약을 눌러 완료 → 그 줄이 ✓ · 다음 모레 · "놓침"이 안 생김',t['d']==T(30,9) and g[0][0].startswith('12/27 09:00') and '✓' in g[0][0] and '놓침' not in tx,(t['d']==T(30,9),g[0]))
        await ev("lateShut();$('#tk').classList.remove('open');qls('txgrid','0');scrOpen('tx')");await w(600);r=await ev("[...document.querySelectorAll('.txr[data-id=h4],.txr[data-id=h7]')].map(e=>e.querySelector('b').innerText.replace(/\\s+/g,' ')).sort()")
        check('현황판 카드: 쉬는 날 약은 날짜까지("내일 09:00") · 오늘 약은 시각만',r==sorted(['11:00','내일 09:00','모레 09:00','모레 09:00']),r)
        n=await ev("nurseRows().filter(x=>x.p.id==='h4').map(x=>x.t.id)");check('간호사 폰 할 처치: 쉬는 날 약은 안 뜸',n==['po'],n)
        await ev("qls('txgrid','1');qRender()");await w(400);tx=await ev("[...document.querySelectorAll('.txg [data-act=tkopen][data-id=h7]')].map(e=>e.innerText).join(' ')");check('현황판 칸 보기: 이름 칸에 "다음 모레 09:00"','다음 모레 09:00' in tx,tx)
        # ---- 5) ✏ 처치 고치기(이름·간격·다음) · ✏ 용량 ----
        await ev("scrClose&&scrClose();tkOpen('h5');S.hOpen={old:1};S.tkOpenE={e:true,d:true,n:true,m:true,x:true,y:true};tkRender()");await w(500)
        R=lambda i,k:f'[data-tke="{i}"] [data-k={k}]'
        async def save(i): await ev("i=>document.querySelector(`[data-act=tksave][data-t=\"${i}\"]`).click()",i);await w(350);return await TK('h5',i)
        o=await ev("[...document.querySelector('[data-tke=\"e\"] [data-k=dy]').options].map(o=>o.text+(o.selected?'*':''))");nd=await ev("!!document.querySelector('[data-tke=\"d\"] [data-k=dy]')");check('EOD 줄에만 날짜 고르기(오늘·내일·모레·12/31)',o==['오늘','내일','모레*','12/31'] and not nd,(o,nd))
        await pg.fill(R('e','n'),'덱사메타손 IV 0.08mL (0.1mg/kg EOD) 아침');t=await save('e');check('이름만 고쳐 저장 → EOD 다음 날짜 그대로(모레)',t['d']==T(30,9) and t['e']==48 and t['n'].endswith('아침'),t)
        await pg.fill(R('d','n'),'덱사메타손 IV 0.08mL (0.1mg/kg SID) 저녁 전');t=await save('d');check('이름만 고쳐 저장 → SID도 내일 그대로(오늘로 안 당겨짐)',t['d']==T(29,9),t)
        await pg.fill(R('n','d'),'10:30');t=await save('n');tx=await toast();check('시각만 바꾸면 날짜는 그대로(모레 10:30)',t['d']==T(30,10,30) and '다음 모레 10:30' in tx,(t,tx))
        await pg.select_option(R('m','dy'),'2026-12-29');t=await save('m');check('날짜를 내일로 당기기',t['d']==T(29,9),t)
        await pg.select_option(R('x','e'),'48');await w();o=await ev("[...document.querySelector('[data-tke=\"x\"] [data-k=dy]').selectedOptions].map(o=>o.text)");t=await save('x');check('SID를 EOD로 고르면 날짜 칸이 "모레"로 나타나고 그대로 저장',o==['모레'] and t['d']==T(30,9) and t['f']=='EOD' and t['n'].endswith(' EOD)'),(o,t))
        await pg.select_option(R('y','e'),'24');await w();nd=await ev("!!document.querySelector('[data-tke=\"y\"] [data-k=dy]')");t=await save('y');check('EOD를 하루 1번으로 → 날짜 칸이 사라지고 내일부터',not nd and t['d']==T(29,9) and t['f']=='SID',(nd,t))
        r=await ev("(()=>{S.tkOpenE={d:true};S.tkEd={};const p=find('care','h5');const q=t=>{const e=document.createElement('div');e.innerHTML=t;return [...e.querySelectorAll('[data-k=e] option')].map(o=>o.value)};p.tasks.push({id:'w',name:'드레싱',every:24,due:Date.now()+36e5,c:Date.now()});S.tkOpenE.w=true;const h=tkPlanHtml(p);const i=h.indexOf('data-tke=\"w\"'),k=h.indexOf('data-tke=\"d\"');const a=q('<div '+h.slice(i).split('</select>')[0]+'</select></div>'),b=q('<div '+h.slice(k).split('</select>')[0]+'</select></div>');p.tasks.pop();return [a.includes('48'),b.includes('48')]})()");check('간격 고르기: 약에는 EOD 있음 · 드레싱에는 없음',r==[False,True],r)
        await ev("(p=>rxEditOpen(p,p.tasks.find(t=>t.id==='x')))(find('care','h5'))");await w(400);on=await ev("[...document.querySelectorAll('#rxEditBox [data-act=rxfq].on')].map(b=>b.textContent)");await pg.click('#rxEditBox [data-act=rxfq][data-v=SID]');await w();await pg.click('#rxEditBox [data-act=rxeditsave]');await w(400);t=await TK('h5','x')
        check('✏ 용량 창에 EOD가 골라져 있고, SID로 바꿔 저장 → 내일',on==['EOD'] and t['d']==T(29,9) and t['e']==24 and t['n'].endswith(' SID)'),(on,t))
        await ev("(p=>rxEditOpen(p,p.tasks.find(t=>t.id==='x')))(find('care','h5'))");await w(400);await pg.click('#rxEditBox [data-act=rxfq][data-v=EOD]');await w();await pg.click('#rxEditBox [data-act=rxeditsave]');await w(400);t=await TK('h5','x');tx=await toast();check('다시 EOD로 저장 → 모레 · 알림에 날짜',t['d']==T(30,9) and t['e']==48 and '다음 모레 09:00' in tx,(t,tx))
        f=await ev("(p=>{const t=p.tasks.find(t=>t.id==='y'),o=t.every;t.every=6;rxEditOpen(p,t);const f=S.rx.f;t.every=o;S.rx={k:null,d:'',c:'',f:'',i:''};tkRender();return [t.rx.f,f]})(find('care','h5'))");check('예전 버전에서 6시간으로 바꾼 약(약 정보는 SID)도 ✏ 용량에서 q6h로 열림',f==['SID','q6h'],f)
        await ev("(p=>{const t=p.tasks.find(t=>t.id==='y');evSet(t,6);save('care');rxEditOpen(p,t)})(find('care','h5'))");await w(400);on=await ev("[...document.querySelectorAll('#rxEditBox [data-act=rxfq].on')].map(b=>b.textContent)");await pg.fill('#rxEditBox #rxD','0.15');await w();await pg.click('#rxEditBox [data-act=rxeditsave]');await w(400);t=await TK('h5','y')
        check('6시간마다인 약의 용량만 고치면 간격은 그대로(BID로 안 바뀜)',on==['q6h'] and t['e']==6 and t['n'].endswith('(0.15mg/kg q6h)') and t['f']=='q6h',(on,t))
        n=await ev("rxReweigh(find('care','h5'),5).filter(x=>x.t.id==='x').map(x=>x.nm)");check('체중을 바꿔도 EOD 그대로 · mL만 다시 계산',n==['덱사메타손 IV 0.1mL (0.1mg/kg EOD)'],n)
        # ---- 6) 차트 복사 · 하루 최대 · 퇴원 안내 ----
        tx=await ev("(p=>tkChartTxt(p,tkToday(p)))(find('care','h2'))");check('차트 복사에 EOD로 나옴','(0.1mg/kg EOD)' in tx,tx[:120])
        r=await ev("['EOD','SID','1회','CRI','BID','TID','QID'].map(fqN)");check('하루 횟수: EOD는 주는 날 한 번(반으로 깎지 않음)',r==[1,1,1,1,2,3,4],r)
        m=await ev("dnMeds(find('care','h6'))");check('퇴원 안내: EOD는 이틀에 한 번·아침 · BID는 그대로',{x['n']:(x['t'],x.get('e',0)) for x in m}=={'처방약':(['아침'],1),'유산균':(['아침','저녁'],0)},m)
        r=await ev("(()=>{const p={tasks:[{id:'q',name:'경구약 PO · 처방약 · 식후 (BID)',every:12,due:Date.now(),c:Date.now()}]};evSet(p.tasks[0],6);const m=dnMeds(p)[0];return [p.tasks[0].name,txShort(p.tasks[0].name),m.n,m.t.length]})()");r2=await ev("(p=>{const t={id:'zz',name:'트라마돌 IV 0.16mL (2mg/kg q6h)',every:6,due:Date.now()+36e5,c:Date.now()};p.tasks.push(t);rxEditOpen(p,t);const f=S.rx.f;S.rx={k:null,d:'',c:'',f:'',i:''};p.tasks.pop();tkRender();return f})(find('care','h5'))");check('약 정보가 없는 예전 줄도 이름의 q6h를 알아봄',r2=='q6h',r2);check('경구약 간격을 6시간으로 → 이름은 (q6h) · 줄 이름과 퇴원 안내 약 이름에는 안 섞임 · 하루 4번',r==['경구약 PO · 처방약 · 식후 (q6h)','경구약 PO · 처방약 · 식후','처방약',4],r)
        await ev("dnOpen('h6')");await w(700);on=await ev("[...document.querySelectorAll('#dnS [data-act=dnme]')].map(b=>b.textContent+(b.classList.contains('on')?'*':''))");tx=await ev("dnText(find('care','h6'))");H1=await ev("S.dn.c.height");check('안내문 글: "이틀에 한 번 · 아침"',on==['이틀에 한 번'+('*' if x['n']=='처방약' else '') for x in m] and '처방약 1포 · 이틀에 한 번 · 아침 · 식후' in tx and '유산균 · 아침·저녁' in tx,(on,tx))
        if '--shots' in sys.argv: await pg.locator('#dnImg').screenshot(path='/tmp/eod_dn.png')
        await pg.click('#dnS [data-act=dnme].on');await w(700);tx=await ev("dnText(find('care','h6'))");H2=await ev("S.dn.c.height");check('단추로 끄면 글과 그림에서 빠짐','이틀에' not in tx and H1-H2==24,(H1,H2))
        await ev("dnClose()")
        # ---- 7) 폰 ----
        ph=await page(viewport={'width':360,'height':780},is_mobile=True,has_touch=True);await ph.evaluate("tkOpen('h7')");await ph.wait_for_timeout(400);await ph.evaluate("dpOpen(find('care','h7'),Date.now());document.querySelector('[data-act=dppick]').click()");await ph.wait_for_timeout(300)
        r=await ph.evaluate("(()=>{const s=document.querySelector('#dpM .sheet').getBoundingClientRect();return [...document.querySelectorAll('#dpM [data-act=dpfq]')].every(b=>{const r=b.getBoundingClientRect();return r.left>=s.left&&r.right<=s.right&&r.width>=50&&b.scrollWidth<=b.clientWidth+1})})()");check('폰 360폭: 간격 단추 6개가 안 잘림',r)
        await ph.evaluate("shClose();$('#tk').classList.remove('open');render()");await ph.wait_for_timeout(300);tx=await ph.evaluate("[...document.querySelectorAll('.tile[data-id=h7]')].map(e=>e.innerText).join(' ')");check('환축 카드: "다음 모레 09:00" · 경구약 EOD','다음 모레 09:00' in tx and '경구약 · EOD' in tx,tx.replace('\n',' ')[:140])
        await ph.evaluate("dnOpen('h6')");await ph.wait_for_timeout(700)
        r=await ph.evaluate("(()=>{const s=document.querySelector('#dnS').getBoundingClientRect(),L=[...document.querySelectorAll('#dnS .dnm .dnc')];return [L.length,L.filter(b=>b.scrollHeight>b.clientHeight+1||b.getBoundingClientRect().right>s.right).map(b=>b.textContent)]})()");check('폰 퇴원 안내: 약 단추 글자가 안 눌리고 안 잘림',r==[16,[]],r)
        check('errors []',not errs,errs);print('errors',errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED');raise SystemExit(0 if ok else 1)
asyncio.run(main())
