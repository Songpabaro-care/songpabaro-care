# 🧾 '수의 처치' 복사에 검진 기록(⚡ 빠른 체크 · 📋 S·O·A·P)도 같이: 새것만 · 이번 입원·내원 것만 · 간호사 로그인이면 안 들어감 · ↩ 되돌리기 · 따로 복사한 것과 안 겹침
# + 작은 채팅창에서 🧾를 눌렀을 때 큰 창이 가려져 있거나 검진 탭이어도 그 사이 들어온 기록이 빠지지 않음
# python3 -m http.server 8123 (저장소 폴더) 후 실행 · 다른 주소의 앱으로 확인: APP=http://…
import json,re,asyncio,time,os
from playwright.async_api import async_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(HERE,'lagsync_t.py'),encoding='utf-8').read();exec(src[:src.index('\nasync def 연달아')])   # 실시간까지 흉내 내는 가짜 방(World)
iv=open(os.path.join(HERE,'ivlogin_t.py'),encoding='utf-8').read();i=iv.index('FAKE="""');FAKE=iv[i+8:iv.index('"""',i+8)].replace('\\\\','\\').replace('window.card=','window.cdt=').replace('card:card()','card:cdt()')   # 🧾 프로그램·작은 채팅창 흉내 (앱의 card()는 그대로 두게 이름만 바꿈)
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {str(x)[:900]}'))
    if not c: errs.append(n)
NOW=int(time.time()*1000);MIN=60000;DAY=864*10**5
# 몇 분 전 · 자정 직후에 돌려도 '오늘' 것은 오늘에 있게 간격을 줄임
_l=time.localtime();SC=min(1,max(1,_l.tm_hour*60+_l.tm_min)/70);ago=lambda m:NOW-int(m*MIN*SC)
D=lambda t:time.strftime('%Y-%m-%d',time.localtime(t/1000));MD=lambda t:'%d/%d'%time.localtime(t/1000)[1:3]
def lg(m,text,s=''): t=ago(m);return {"id":f"l{t}{s}","time":time.strftime('%H:%M',time.localtime(t/1000)),"d":D(t),"text":text}
PC='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
PHONE='Mozilla/5.0 (Linux; Android 14; SM-S928N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
VET=["1진료실","김수의 님 - 2026년 12월 26일 13시 42분 48초에 로그인","로그인","미수 보험"];NUR=[VET[0],VET[1].replace('김수의','박간호'),*VET[2:]]
V=[lg(30,"✓ 세포탁심 IV 30 mg/kg · 0.9 mL (BID) · 처치: 박간호"),lg(20,"✓ 드레싱 교체 · 처치: 김수의")];N=[lg(15,"✓ 바이탈 HR 120 RR 24 T 38.5 · 처치: 박간호"),lg(12,"🍽 a/d 캔 1/2캔 줌 → 다 먹음 · 박간호")]
T0=ago(25);PE={"ment":"BAR","bt":"38.6","hr":"130","mur":"NRF"};EYE={"conj_a":"hyperemia","conj_b":"NRF"}
OPEN="id=>{S.ckMode=false;S.sel.checkup=id;render();(document.querySelector('[data-act=pqall]')||{click(){}}).click()}"
CARE=lambda i,n,no,**k:{"id":f"p-care-{NOW-2*60*MIN}-{i}","name":n,"chartNo":no,"species":"dog","breed":"말티즈","category":"입원","dx":"구토","adm":D(NOW-DAY),"logs":[],**k}
CK=lambda ts,n,no,**k:{"id":f"p-checkup-{ts}","name":n,"chartNo":no,"species":"dog","soap":{"s":"","o":"","a":"","p":""},**k}
SOAP={"s":"Vomiting","o":"","a":"Periodontal disease Grade 2, Suspected pancreatitis","p":"CBC & Serum chemistry, Recheck in 1 month"}
class R(World):
    def __init__(s,b,care,cks=(),**extra): s.care={c["id"]:c for c in care};s.cks={c["id"]:c for c in cks};s.extra=extra;super().__init__(b)
    def room(s): return json.loads(json.dumps({"staff":{"list":["김수의","박간호"],"role":{"김수의":"v"}},"care_patients":s.care,"checkup_patients":s.cks,**s.extra}))
    async def go(s,pip=1,ua=PC,vp=(1300,900)):
        s.DB["admins"]={};s.DB["devices"]={"UIDtest0":{"name":"1진료실 PC","ok":True}};s.care1=list(s.care)[0]
        ctx=await s.b.new_context(viewport={"width":vp[0],"height":vp[1]},user_agent=ua,locale='ko-KR');await ctx.add_init_script(INIT);await ctx.expose_binding('__esInit',s.esinit)
        s.p=pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.route(re.compile(r'^https://'),lambda rt:s.handle(rt,0));q=asyncio.Queue();s.Q.append(q);s.tk.append(asyncio.ensure_future(s.pump(pg,q,0)))
        await pg.goto(APP+'?screen=clinic',wait_until='domcontentloaded',timeout=60000);s.pg.append(pg)
        await pg.wait_for_function("()=>typeof S!=='undefined'&&S.live&&S.live.care&&(S.p.care||[]).length>0",timeout=40000);await pg.wait_for_timeout(400);await pg.evaluate(FAKE,pip);return s
    # 🧾 누르기 (인투벳에 who가 로그인)
    async def iv(s,who=VET,pet=None,no=None):
        c=s.care[s.care1];r=await s.p.evaluate("o=>iv(o)",{"pet":pet or c["name"],"nums":[no or c["chartNo"]],"bot":who});await s.p.wait_for_timeout(250);return r
    async def ev(s,js,a=None): return await s.p.evaluate(js,a)
    def c(s,k=''): return s.get(f"{ROOM}/care_patients/{s.care1}"+(f"/{k}" if k else ''))
def heads(t): return [l for l in t.split('\n') if re.match(r'^(■|\[(PE|Eye|Ear|Dent|Ortho|Skin/LN|Others|Dx|DDx)\]|[SOAP]\))',l)]
async def 처치와소견(b):
    print('── ⚡ 소견 + 처치 (수의사 로그인)')
    w=await R(b,[CARE('a','초코','1001',logs=V+N,pe={**PE,**EYE,"wt":"3.1"},peOk={"PE":T0,"Eye":T0})]).go()
    r=await w.iv();t=r['clip'];ck('검진 기록이 맨 위, 그 아래 수의 처치 2건 · 간호 기록은 없음',heads(t)==[heads(t)[0],'[PE]','[Eye]','■ 수의 처치'] and heads(t)[0].startswith('■ 검진 기록 (') and '- BT: 38.6 °C' in t and '- Body weight: 3.1' in t and '세포탁심' in t and '드레싱' in t and '바이탈' not in t and '캔 줌' not in t,t)
    ck('카드에 무엇을 담았는지 나옴',"초코 · 💉 수의 처치 새 기록 2건 + 검진 기록(신체, 눈) 복사했어요" in r['card'] and r['win']=='인투벳',r['card'])
    ck('어느 서식을 옮겼는지 서버에 남음 (처치 기록에는 안 섞임)',set(w.c('cpCk') or {})=={'t','PE','Eye'} and len(w.c('logs'))==4,w.c('cpCk'))
    r2=await w.iv();ck('바로 또 누르면 같은 글을 다시 복사',r2['clip']==t and '방금 복사한 2건 + 검진 기록(신체, 눈)을 다시 복사했어요' in r2['card'],r2)
    await w.ev("()=>tapc('[data-ch=undo]')");await w.p.wait_for_timeout(500);ck('↩ 안 붙였어요 → 소견도 새 기록으로 돌아옴',w.c('cpCk') is None and await w.ev("id=>{const p=find('care',id);return [careRows(p,'new','vet').length,ckNew(p,'new').map(b=>b.k)]}",w.care1)==[2,['PE','Eye']],w.c('cpCk'))
    r=await w.iv();ck('되돌린 뒤 다시 누르면 똑같이 복사',r['clip']==t,r['clip'])
    await w.ev("id=>{const p=find('care',id);p.pe.bt='39.4';save('care')}",w.care1);await w.p.wait_for_timeout(500);r=await w.iv()
    ck('붙인 뒤 체온만 고치면 신체 칸만 (고침)으로 · 눈·처치는 안 나옴',r['clip'].startswith('[IntoVet 입원/수의 처치 - 초코 (1001)] 이어서') and heads(r['clip'])[1:]==['[PE] (고침)'] and 'BT: 39.4' in r['clip'] and '세포탁심' not in r['clip'] and '기록 없음' not in r['clip'] and '검진 기록(신체) 복사했어요' in r['card'],r)
    await w.ev("()=>{S.chLast=null}");r=await w.iv();ck('더 고친 것이 없으면 새 기록이 없다고 하고 클립보드는 원래대로',r['clip']=='원래 글' and '새 기록이 없어요' in r['card'],r)
    b4=w.c('cpCk');r=await w.iv(NUR);ck('간호사 로그인이면 간호 기록만 · 소견 표시는 안 건드림',r['clip'].startswith('[IntoVet 입원/간호 기록') and '검진 기록' not in r['clip'] and '[PE]' not in r['clip'] and w.c('cpCk')==b4,r['clip'])
    await w.close()
    w=await R(b,[CARE('a','초코','1001',logs=V+N,pe=PE,peOk={"PE":T0})]).go();r=await w.iv(NUR)
    ck('새 소견이 있어도 간호사 로그인 복사에는 안 들어가고, 옮긴 것으로 치지도 않음',r['clip'].startswith('[IntoVet 입원/간호 기록') and '검진 기록' not in r['clip'] and '[PE]' not in r['clip'] and not w.c('cpCk'),(r['clip'],w.c('cpCk')))
    ck('간호사 로그인: 남은 수의 몫 버튼에 검진도 있다고 알려 줌',"💉 수의 처치 2건 + 검진도" in r['card'],r['card'])
    await w.ev("()=>tapc('[data-ch=cp][data-v=vet]')");await w.p.wait_for_timeout(400);t=await w.ev("()=>KB.v");ck('그 버튼을 누르면 수의 처치와 검진 기록이 복사됨','[PE]' in t and '세포탁심' in t,t)
    await w.ev("()=>cpUndo(find('care',S.chP.id).id)");await w.p.wait_for_timeout(400)
    await w.ev("()=>{const c=FC.pip.navigator.clipboard,o=c.writeText;c.writeText=async t=>{if(/^\\[IntoVet/.test(t))throw new Error('focus');return o(t)};FC.pip.document.execCommand=()=>false}");r=await w.iv()
    ck("복사가 막히면 '옮김'으로 표시하지 않음",'복사하지 못했어요' in r['card'] and not w.c('cpCk'),(r['card'],w.c('cpCk')));await w.close()
async def 검진카드(b):
    print('── 📋 검진 카드 S·O·A·P')
    care=CARE('b','나비','1002',species="cat",category="외래",adm="",pe={"bt":"38.9"},peOk={"PE":T0});k=CK(ago(60),'나비','1002',species="cat",pe={"wt":"4.2","bt":"38.9","hr":"180","calc":"2","xtv":"NRF"},peOk={"PE":T0,"Dent":T0},soap={**SOAP,"o":"직접 쓴 소견"});k["from"]=care["id"]
    w=await R(b,[care],[k],rcl={"1002":{"nm":"나비","rc":"2027-06-01"}}).go();ck('검진 탭은 아직 안 열었음 (방 사본에서 읽음)',not await w.ev("()=>(S.p.checkup||[]).length"))
    r=await w.iv();t=r['clip'];so=await w.ev("()=>soapChart(cardPts('checkup')[0])");miss=[l for l in so.split('\n')[1:] if re.match(r'^(- .|\[)',l) and l not in t.split('\n')]
    ck('SOAP 복사에 나오는 줄이 빠짐없이 들어감 (처치가 없어도 복사됨)',not miss and [h[:2] for h in heads(t)]==['■ ','S)','O)','[P','[D','[O','A)','[D','[D','P)'] and '직접 쓴 소견' in t and '기록 없음' not in t,(miss,heads(t),t))
    ck('같은 소견이 두 카드에 있어도 한 번만',t.count('- BT:')==1 and t.count('[PE]')==1,t);ck('카드에는 짧게',"나비 · 검진 기록(S·O·A·P) 복사했어요" in r['card'],r['card'])
    await w.p.wait_for_timeout(300);ck('SOAP 복사처럼 서버 PC 보관·재검 날짜도 남김',len(w.get(ROOM+'/ckq') or {})==1 and (w.get(ROOM+'/rcl/1002') or {}).get('d')==D(NOW),(w.get(ROOM+'/ckq'),w.get(ROOM+'/rcl')))
    ck('검진 카드 자체는 안 바뀜',w.get(f"{ROOM}/checkup_patients/{k['id']}")==json.loads(json.dumps(k)),w.get(f"{ROOM}/checkup_patients/{k['id']}"))
    # Dx↔DDx만 바꿔도 A만 다시
    await w.ev("async id=>{setRoom('checkup');await new Promise(r=>setTimeout(r,500));const p=find('checkup',id);p.soap.ax={[fk('Suspected pancreatitis')]:'Dx'};save('checkup')}",k["id"]);await w.p.wait_for_timeout(500);r=await w.iv();ck('A에서 Dx·DDx만 바꿔도 A만 다시',[h.split(' (')[0] for h in heads(r['clip'])][1:3]==['A)','[Dx]'] and '[PE]' not in r['clip'] and 'P)' not in r['clip'],r['clip']);await w.close()
    k2=json.loads(json.dumps(k));k2["soap"]["p"]="CBC & Serum chemistry";w=await R(b,[care],[k2],rcl={"1002":{"nm":"나비","rc":"2027-06-01"}}).go();await w.iv();ck('P에 재검 날짜가 없으면 전에 잡아 둔 재검 예정은 그대로',(w.get(ROOM+'/rcl/1002') or {}).get('rc')=="2027-06-01" and w.get(ROOM+'/ckq'),w.get(ROOM+'/rcl'));await w.close()
    w=await R(b,[CARE('b','나비','1002',pe={"wt":"4.2"})],[CK(ago(60),'나비','1002',pe={"wt":"4.2"})]).go();r=await w.iv();ck('체중만 있는 카드는 검진 기록으로 안 봄',r['clip']=='원래 글' and '새 기록이 없어요' in r['card'],r);await w.close()
async def 재진(b):
    print('── 재진: 지난번 검진 카드가 남아 있을 때')
    OLD=NOW-30*DAY;k=CK(OLD,'콩이','1004',pe={**PE,"bt":"39.9","calc":"3","omloc":"104 buccal","oms":"[]"},peOk={"PE":OLD,"Dent":OLD},soap={"s":"Old cough","o":"","a":"Overweight, Periodontal disease Grade 3","aAuto":["Periodontal disease Grade 3"],"p":"Recheck in 6 months"},soAt={"s":OLD,"a":OLD,"p":OLD})
    w=await R(b,[CARE('d','콩이','1004',logs=V)],[k]).go();r=await w.iv();ck('지난번 소견·S·A·P는 안 들어감 · 알림도 없음',heads(r['clip'])==[] and '세포탁심' in r['clip'] and '⚠' not in r['card'] and not w.get(ROOM+'/ckq'),r)
    await w.ev("async id=>{setRoom('checkup');await new Promise(r=>setTimeout(r,500));const p=find('checkup',id);p.soap.s='Vomiting';p.pe.bt='38.4';save('checkup')}",k["id"]);await w.p.wait_for_timeout(500);x=w.get(f"{ROOM}/checkup_patients/{k['id']}/soAt")
    ck('S를 고치면 그 글에만 적은 시각이 남음 (A·P는 지난번 시각 그대로)',x['s']>NOW-MIN and x['a']==OLD and x['p']==OLD,x)
    r=await w.iv();t=r['clip'];ck('그 카드를 다시 쓰면 이번에 적은 S와 신체 칸만',[h.split(' (')[0] for h in heads(t)]==['■ 검진 기록','S)','O)','[PE]'] and 'Vomiting' in t and '38.4' in t and 'Overweight' not in t and 'Recheck' not in t and 'Calculus' not in t,t)
    await w.ev("id=>{const p=find('checkup',id);p.pe.calc='2';save('checkup')}",k["id"]);await w.p.wait_for_timeout(1700);r=await w.iv();t=r['clip'];ck('이번에 고친 치석 때문에 자동 A가 바뀌면 A도 들어감',[h.split(' (')[0] for h in heads(t)]==['■ 검진 기록','O)','[Dent]','A)','[Dx]'] and 'Periodontal disease Grade 2' in t and 'Grade 3' not in t and 'P)' not in t,t);await w.close()
    # 아무도 안 고친 예전 글에 '오늘 적은 시각'이 찍히면 지난번 진단이 오늘 차트에 들어감
    oth=CK(ago(60),'두부','1009',pe={},soap={"s":"","o":"","a":"","p":""});SV="id=>{const p=find('checkup',id);p.soap.s='Cough';save('checkup')}";day=lambda x:sorted({round((NOW-t)/DAY) for f in ('peOk','soAt') for t in (x.get(f) or {}).values()})
    for nm,ex in (('앱이 바뀌어 서식에 칸이 늘어나도(값 지문이 달라짐)',{"peSig":{"PE":"x","Dent":"y"}}),('예전 낱말(r/o)이 새 낱말로 바뀌어도',{"soap":{"s":"Old cough","o":"","a":"Hepatopathy r/o (elevated liver enzymes), Anemia r/o","p":"Recheck in 6 months"},"pe":{**k["pe"],"lung":"Chronic bronchitis r/o"},"peSig":{"PE":"x"}})):
        w=await R(b,[CARE('d','콩이','1004',logs=V)],[{**k,**ex},oth]).go();await w.ev("()=>setRoom('checkup')");await w.p.wait_for_timeout(500);await w.ev(SV,oth["id"]);await w.p.wait_for_timeout(700);r=await w.iv();x=w.get(f"{ROOM}/checkup_patients/{k['id']}")
        ck(f'{nm} 안 고친 예전 카드의 적은 시각은 그대로 · 오늘 차트에 안 들어감',day(x)==[30] and heads(r['clip'])==[] and '세포탁심' in r['clip'],(day(x),r['clip']));await w.close()
    w=await R(b,[CARE('d','콩이','1004',logs=V)],[k,oth]).go();await w.ev("()=>setRoom('checkup')");await w.p.wait_for_timeout(500)
    await w.ev("async id=>{window.__c=clone(find('checkup',id));S.p.checkup=S.p.checkup.filter(x=>x.id!==id);await save('checkup')}",k["id"]);await w.p.wait_for_timeout(1800);gone=w.get(f"{ROOM}/checkup_patients/{k['id']}") is None
    await w.ev("()=>{S.p.checkup.push(window.__c);save('checkup')}");await w.p.wait_for_timeout(700);r=await w.iv();x=w.get(f"{ROOM}/checkup_patients/{k['id']}") or {};ck('지웠다 되살린 예전 카드도 마찬가지',gone and day(x)==[30] and heads(r['clip'])==[],(gone,day(x),r['clip']))
    # 화면의 칩을 실제로 눌러서 적기
    await w.ev(OPEN,k["id"]);await w.p.wait_for_timeout(400);v=await w.ev("()=>{const b=[...document.querySelectorAll('[data-act=soap][data-k=S]')].find(x=>!x.classList.contains('sel')&&!x.classList.contains('on'));b.click();return b.dataset.v}");await w.p.wait_for_timeout(900);r=await w.iv();t=r['clip'];x=w.get(f"{ROOM}/checkup_patients/{k['id']}")
    ck('S 칩을 눌러 적으면 이번에 적은 S로 들어감 · A·P는 그대로 지난번 것',v in x['soap']['s'] and x['soAt']['s']>NOW-MIN and x['soAt']['a']==OLD and [h.split(' (')[0] for h in heads(t)]==['■ 검진 기록','S)'] and v in t,(v,x.get('soap'),x.get('soAt'),t))
    # 보관: 📋 SOAP이 보관하는 것과 같은 카드 전체 · 재검 날짜는 P를 옮길 때만
    n0=len(w.get(ROOM+'/ckq') or {});await w.ev("id=>{const p=find('checkup',id);p.soap.p='Recheck in 3 months';save('checkup')}",k["id"]);await w.p.wait_for_timeout(500);r=await w.iv();await w.p.wait_for_timeout(300);q=list((w.get(ROOM+'/ckq') or {}).values());rc=w.get(ROOM+'/rcl/1004') or {}
    ck('이번에 P를 적으면 서버 PC 보관·재검 날짜 · 보관은 SOAP 복사처럼 카드 전체',n0==0 and len(q)==1 and q[0]['soap']['a']==k['soap']['a'] and q[0]['pe'].get('calc')=='3' and rc.get('d')==D(NOW) and 'Overweight' not in r['clip'],(n0,q,rc))
    w.write(ROOM+'/rcl/1004',{**rc,"d":"2026-01-01","rc":"2026-04-01"});await w.ev("id=>{const p=find('checkup',id);p.pe.bt='38.8';save('checkup')}",k["id"]);await w.p.wait_for_timeout(1700);r=await w.iv();await w.p.wait_for_timeout(300)
    ck('체온만 고쳐 옮기면 재검 날짜는 안 밀림','38.8' in r['clip'] and (w.get(ROOM+'/rcl/1004') or {}).get('rc')=="2026-04-01",(r['clip'],w.get(ROOM+'/rcl/1004')));await w.close()
    k2=json.loads(json.dumps(k));del k2["soAt"];w=await R(b,[CARE('d','콩이','1004',pe={"conj_a":"hyperemia"},peOk={"Eye":T0})],[k2]).go();r=await w.iv();t=r['clip'];ck('적은 시각을 모르는 S·A·P(예전에 적은 것)는 빼고, 뺐다고 알려 줌',[h.split(' (')[0] for h in heads(t)]==['■ 검진 기록','[Eye]'] and 'S·A·P는 뺐어요' in r['card'],r);await w.close()
    k3=CK(OLD,'콩이','1004',pe={**PE,"bt":"38.4"},peOk={"PE":T0});w=await R(b,[CARE('d','콩이','1004',pe={"bt":"39.1"},peOk={"PE":ago(15)})],[k3]).go();r=await w.iv();t=r['clip'];ck('같은 칸을 두 곳에 적었으면 나중에 적은 값, 나머지는 채움','BT: 39.1' in t and '38.4' not in t and 'HR: 130' in t and t.count('[PE]')==1,t);await w.close()
async def 따로복사(b):
    print('── ⚡·📋 화면에서 따로 복사한 뒤 🧾')
    w=await R(b,[CARE('a','초코','1001',logs=V,pe={**PE,**EYE},peOk={"PE":T0,"Eye":T0})]).go()
    await w.ev("id=>{qls('ckCats',JSON.stringify(['PE']));ckOpenQuick(id)}",w.care1);await w.p.wait_for_timeout(600);await w.ev("()=>document.querySelector('[data-act=ckcopy]').click()");await w.p.wait_for_timeout(600)
    ck('⚡ 고른 서식 복사 → 그 서식만 옮긴 것으로',set(w.c('cpCk') or {})=={'t','PE'} and '[PE]' in await w.ev("()=>KB.v"),(w.c('cpCk'),await w.ev("()=>KB.v")))
    r=await w.iv();ck('🧾에는 아직 안 옮긴 눈과 처치만',heads(r['clip'])[1:]==['[Eye]','■ 수의 처치'],r['clip']);await w.close()
    care=CARE('b','나비','1002',logs=V);k=CK(ago(60),'나비','1002',pe=PE,peOk={"PE":T0},soap=SOAP);k["from"]=care["id"]
    w=await R(b,[care],[k]).go();await w.ev("()=>setRoom('checkup')");await w.p.wait_for_timeout(500);await w.ev(OPEN,k["id"]);await w.p.wait_for_timeout(500);await w.ev("()=>document.querySelector('[data-act=copy]').click()");await w.p.wait_for_timeout(600)
    r=await w.iv();ck('📋 SOAP을 복사한 뒤 검진 탭에 둔 채 🧾 → 처치만 (소견이 또 안 들어감)',heads(r['clip'])==[] and '세포탁심' in r['clip'],(r['clip'],w.c('cpCk')));await w.close()
    k["pe"]={**PE,**EYE};k["peOk"]={"PE":T0,"Eye":T0};k["soap"]={"s":"","o":"","a":"","p":""};w=await R(b,[care],[k]).go();await w.ev("()=>setRoom('checkup')");await w.p.wait_for_timeout(500);await w.ev(OPEN,k["id"]);await w.p.wait_for_timeout(400);await w.ev("()=>{S.oCat='Eye';render()}");await w.p.wait_for_timeout(300);await w.ev("()=>document.querySelector('[data-act=copyosub]').click()");await w.p.wait_for_timeout(600)
    r=await w.iv();ck("검진 화면에서 'Eye 소견만 바로 복사'한 뒤 🧾 → 신체 칸과 처치만",[h.split(' (')[0] for h in heads(r['clip'])]==['■ 검진 기록','[PE]','■ 수의 처치'],(r['clip'],w.c('cpCk')));await w.close()
    w=await R(b,[CARE('a','초코','1001',logs=V,pe=PE,peOk={"PE":T0})]).go(0,PHONE,(412,900));await w.ev("id=>copyCare(find('care',id),'new')",w.care1);await w.p.wait_for_timeout(400);t=await w.ev("()=>KB.v");ck('폰에서 복사하면 소견도 담기지만 옮긴 것으로 치지 않음','[PE]' in t and '세포탁심' in t and not w.c('cpCk') and not w.c('cpAt'),(t,w.c('cpCk')));await w.close()
async def 보드(b):
    print('── 🖥 차트 복사 보드')
    Y=NOW-DAY;w=await R(b,[CARE('a','초코','1001',id=f"p-care-{Y-60*MIN}-a",logs=V+N,pe={**PE,**EYE},peOk={"PE":T0,"Eye":Y}),CARE('c','보리','1003',logs=V)]).go(0,vp=(1500,950))
    await w.ev("id=>{if(!S.pc)pcOpen();S.pcSc='vet';pcPick(id)}",w.care1);await w.p.wait_for_timeout(400);P=lambda s:w.ev("s=>[...document.querySelectorAll(s)].map(e=>e.innerText.replace(/\\s+/g,' ').trim())",s)
    ck("환축 줄에 '새 2 + 검진', 검진이 없으면 '새 2'",[x for x in await P('.pcr .pcnew') if x.startswith('새')]==['새 2 + 검진','새 2'],await P('.pcr .pcnew'))
    ck('큰 버튼과 고르는 칸에 검진이 함께 나옴',(await P('.pcbig'))[0].startswith('📋 💉 수의 처치 새 기록 2건 + 검진 기록(신체, 눈) 복사하기') and (await P('.pcseg button'))[:3]==['새 기록 2건 + 검진','오늘 기록 2건 + 검진','전체 기록 2건 + 검진'] and (await P('.pcseg button'))[3:]==['전체 4건 + 검진','💉 수의 처치 2건 + 검진','🩺 간호 기록 2건'],(await P('.pcbig'),await P('.pcseg button')))
    pv=(await P('.pcck pre'))[0];ck('미리보기에 소견이 보이고, 다른 날 적은 서식에는 날짜가 붙음','[PE]' in pv and f'[Eye] ({MD(Y)} 기록)' in pv,pv)
    await w.ev("()=>pcCopy('today')");await w.p.wait_for_timeout(500);t=await w.ev("()=>KB.v");ck("'오늘 기록'에는 오늘 적은 서식만 · 어제 서식은 '새 기록'에 남음",'[PE]' in t and '[Eye]' not in t and set(w.c('cpCk'))=={'t','PE'} and await w.ev("id=>ckNew(find('care',id),'new').map(b=>b.k)",w.care1)==['Eye'],(t,w.c('cpCk')))
    await w.ev("id=>{S.pcDone=null;S.pcMode='new';pcRender()}",w.care1);await w.ev("()=>pcCopy()");await w.p.wait_for_timeout(500);t=await w.ev("()=>KB.v");ck('이어서 새 기록을 복사하면 어제 눈 소견만 · 끝나면 복사했다고 나옴','[Eye]' in t and '[PE]' not in t and '검진 기록(눈)을 복사했어요' in ' '.join(await P('.pcok')) and '방금 복사한 검진 기록(눈) 다시 복사' in ' '.join(await P('.pcbig')),(t,await P('.pcok'),await P('.pcbig')))
    ck('다 옮긴 환축은 표시가 없어짐',[x for x in await P('.pcr .pcnew') if x.startswith('새')]==['새 2'],await P('.pcr .pcnew'))
    b4=w.c('cpCk');await w.ev(f"id=>copyCare(find('care',id),'d:{D(Y)}')",w.care1);await w.p.wait_for_timeout(400);t=await w.ev("()=>KB.v");ck('📅 날짜 골라 복사: 그날 적은 소견만 · 옮긴 표시는 그대로','[Eye]' in t and '[PE]' not in t and w.c('cpCk')==b4,t)
    await w.ev("()=>{S.pcDone=null;S.pcMode='all';pcRender()}");ck("'전체 기록'은 옮긴 것까지 모두",'[PE]' in (await P('.pcck pre'))[0] and '[Eye]' in (await P('.pcck pre'))[0])
    await w.ev("()=>document.querySelector('[data-act=cpck]').click()");await w.p.wait_for_timeout(300);ck("'빼기'를 누르면 이 PC는 처치만",not await P('.pcck pre') and (await P('.pcbig'))[0].startswith('📋 💉 수의 처치 전체 기록 2건 복사하기') and '검진' not in ' '.join(await P('.pcseg button')),(await P('.pcbig'),await P('.pcseg button')))
    await w.ev("id=>{const p=find('care',id);p.pe.bt='39.4';save('care');S.pcMode='new'}",w.care1);await w.p.wait_for_timeout(300);await w.ev("id=>copyCare(find('care',id),'all','vet')",w.care1);await w.p.wait_for_timeout(400);await w.ev("()=>document.querySelector('[data-act=cpck]').click()");await w.p.wait_for_timeout(300)
    ck("'다시 넣기'를 누르면, 빼고 복사한 동안 고친 소견이 새것으로 남아 있음",'BT: 39.4' in ' '.join(await P('.pcck pre')) and await w.ev("()=>localStorage.getItem('cpck')") is None,await P('.pcck'));await w.close()
async def 멈춘목록(b):
    print('── 작은 채팅창에서 🧾: 큰 창이 검진 탭이거나 가려져 있을 때')
    for nm,js in (('검진 탭을 보고 있어도',"()=>setRoom('checkup')"),('큰 창이 가려져 있어도',"()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))}")):
        w=await R(b,[CARE('a','초코','1001',logs=V[:1])],[CK(ago(60),'두부','1009')]).go();await w.ev(js);await w.p.wait_for_timeout(500)
        w.write(f"{ROOM}/care_patients/{w.care1}/logs",[lg(0,"✓ 메토클로프라미드 IV 0.5 mg/kg · 0.3 mL · 처치: 박간호",'zz')]+V[:1]);w.write(f"{ROOM}/care_patients/{w.care1}/pe",{"bt":"39.4"});w.write(f"{ROOM}/care_patients/{w.care1}/peOk",{"PE":NOW});await w.p.wait_for_timeout(400)
        r=await w.iv();ck(f'{nm} 그 사이 들어온 처치와 소견이 들어감','메토클로프라미드' in r['clip'] and 'BT: 39.4' in r['clip'],r);await w.close()
    w=await R(b,[CARE('a','초코','1001')],[CK(NOW,'두부','1009',pe=PE,peOk={"PE":T0},soap=SOAP)]).go(0);r=await w.iv(pet='두부',no='1009');ck('검진 카드만 있는 환축은 검진 탭을 안 열었어도 찾아서 보드에 SOAP을 띄움',await w.ev("()=>S.pcSel")==f'p-checkup-{NOW}' and 'Vomiting' in await w.ev("()=>document.querySelector('.pcpanel').innerText") and r['clip']=='원래 글',(r['toast'],r['clip']));await w.close()
async def 날짜(b):
    print('── 날이 바뀔 때 · 이 기능이 생기기 전에 복사한 환축')
    w=await R(b,[CARE('a','초코','1001',pe=PE,peOk={"PE":T0})]).go();await w.iv()
    await w.ev("id=>{const p=find('care',id);p.peOk.PE=Date.now();save('care')}",w.care1);await w.p.wait_for_timeout(400);ck("같은 날 '이전과 같음'은 새 기록이 아님",await w.ev("id=>ckNew(find('care',id),'new').length",w.care1)==0)
    g=w.c('cpCk/PE').split('@')[0];w.write(f"{ROOM}/care_patients/{w.care1}/cpCk/PE",f"{g}@{T0-DAY}");await w.p.wait_for_timeout(1700);await w.ev("()=>{S.chLast=null}");r=await w.iv();ck("다음 날 '이전과 같음'으로 다시 보면 새 기록 · (고침)은 안 붙음",'[PE]' in r['clip'] and '고침' not in r['clip'],r['clip']);await w.close()
    Y=NOW-DAY;w=await R(b,[CARE('a','초코','1001',id=f"p-care-{Y}-a",pe=PE,peOk={"PE":Y})]).go();await w.ev("id=>ckFromCare(id)",w.care1);await w.p.wait_for_timeout(700);k=list(w.get(ROOM+'/checkup_patients').values())[0]
    ck('어제 적은 소견을 오늘 검진 카드로 넘겨도 어제 적은 것으로 남음',k['peOk']['PE']==Y,k.get('peOk'));r=await w.iv();ck('복사한 글의 시각도 어제',f"■ 검진 기록 ({time.strftime('%m/%d',time.localtime(Y/1000))}" in r['clip'],r['clip'][:300]);await w.close()
    for nm,at,exp in (('마지막 복사 전에 적은 소견은 이미 옮긴 것으로 봄',ago(20),0),('마지막 복사 뒤에 적은 소견은 새 기록',ago(30),1)):
        w=await R(b,[CARE('a','초코','1001',pe=PE,peOk={"PE":T0},cpV2=at,cpV=at)]).go();ck(f'전부터 쓰던 환축: {nm}',await w.ev("id=>ckNew(find('care',id),'new').length",w.care1)==exp);await w.close()
    w=await R(b,[CARE('a','초코','1001',pe={**PE,**EYE},peOk={"PE":T0,"Eye":T0})]).go();await w.iv();x=await w.ev("id=>{const p=find('care',id);OSC.forEach(c=>c.r.unshift({k:'zz'+c.t.length,t:'새 칸',o:[]}));return ckNew(p,'new').map(b=>b.k)}",w.care1);ck('앱이 바뀌어 서식에 빈 칸이 늘어도, 옮긴 소견이 다시 새 기록이 되지 않음',x==[],x);await w.close()
    # 며칠 전 안 옮긴 처치가 있는데 오늘 소견만 '오늘 기록'으로 복사
    O=NOW-3*DAY;w=await R(b,[CARE('a','초코','1001',id=f"p-care-{O-DAY}-a",logs=[{"id":f"l{O}","time":"10:00","d":D(O),"text":"✓ 세포탁심 IV 30 mg/kg · 처치: 박간호"}],pe=PE,peOk={"PE":T0})]).go();await w.ev("id=>copyCare(find('care',id),'today','vet')",w.care1);await w.p.wait_for_timeout(400)
    ck("'오늘 기록'으로 소견만 옮기면, 며칠 전 안 옮긴 처치는 '새 기록'에 그대로",'[PE]' in await w.ev("()=>KB.v") and '세포탁심' not in await w.ev("()=>KB.v") and await w.ev("id=>{const p=find('care',id);return [careRows(p,'new','vet').length,ckNew(p,'new').length]}",w.care1)==[1,0],await w.ev("()=>KB.v"));await w.close()
    # 자정: 어제 23:50에 적은 소견을 오늘 복사
    w=await R(b,[CARE('a','초코','1001')]).go();x=await w.ev("id=>{const p=find('care',id),t=dayS(Date.now())-6e5;p.pe={bt:'38.6'};p.peOk={PE:t};return [ckNew(p,'new').length,ckNew(p,'today').length,ckTxt(ckNew(p,'new'))[0],fmtDT(t)]}",w.care1);ck('자정 전에 적은 소견: 새 기록에는 어제 시각으로, 오늘 기록에는 안 나옴',x[:2]==[1,0] and x[3] in x[2],x);await w.close()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else '/opt/pw-browsers/chromium')
        for f in (처치와소견,검진카드,재진,따로복사,보드,멈춘목록,날짜):
            if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: await f(b)
        await b.close()
    print('errors',errs)
    if errs: raise SystemExit(1)
    print('ALL OK')
asyncio.run(main())
