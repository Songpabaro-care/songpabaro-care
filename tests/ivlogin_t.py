# 🔑 🧾 한 번 → 인투벳에 로그인한 사람(수의사/간호사)에 따라 그 사람 몫의 새 기록만 바로 복사
#  이름 찾기(맨 아래 줄 글자 여러 모양) · 처음 보는 이름 한 번 묻기 · 상대 쪽 기록은 '새 기록'에 남기 · 다시 누르면 같은 내용 · ↩ 안 붙였어요 · 이 PC 고정 · 보드만 · 예전 프로그램
#  메모·식이·수액 확인이 간호 기록으로 들어가는지 · 예전 버전이 남긴 복사 표시와 섞여도 빠지거나 겹치지 않는지
# 화면 읽기 프로그램(splan.ps1)은 흉내만 냄 → 진짜 프로그램은 tests/splan_t.py
import asyncio,re,json,time
from urllib.parse import unquote
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')].replace("path=m.group(1)","path=unquote(m.group(1))"))   # 진짜 서버처럼 주소의 한글 이름(%EB…)을 풀어서 저장
from playwright.async_api import async_playwright
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: errs.append(n)
NOW=int(time.time()*1000);H=3600000
VR=lambda r:r['clip'].count(' \t120 \t24 \t38.5 \t박간호')==1   # 바이탈은 줄이 아니라 시간별 표의 한 줄 (자세히는 tests/vittab_t.py)
def lg(h,text,**k): t=NOW-int(h*H);return {"id":f"l{t}{k.pop('s','')}","time":time.strftime('%H:%M',time.localtime(t/1000)),"d":time.strftime('%Y-%m-%d',time.localtime(t/1000)),"text":text,**k}
V=[lg(3,"✓ 세포탁심 IV 30 mg/kg · 0.9 mL (BID) · 처치: 박간호"),lg(2.9,"✓ 드레싱 교체 · 처치: 김수의")]
N=[lg(2.8,"✓ 바이탈 HR 120 RR 24 T 38.5 · 처치: 박간호"),lg(2.7,"메모 · 물을 잘 마심"),lg(2.6,"🍽 a/d 캔 1/2캔 줌 → 다 먹음 · 박간호"),lg(2.5,"✓ 수액 확인 · 처치: 박간호"),lg(2.4,"🤮 구토 1회 · 박간호")]
def pt(i,name,no,logs,**k): return {"id":i,"name":name,"species":"cat","category":"입원","chartNo":no,"adm":time.strftime('%Y-%m-%d'),"logs":sorted(logs,key=lambda l:l['id'],reverse=True),**k}
LOGIN=[(["박간호"],"박간호","n"),(["사용자 : 박간호","2026-12-24","오전 08:36","CAPS","NUM"],"박간호","n"),(["홍길동","송파바로동물병원","Ver 3.2.1","NUM"],"홍길동",""),(["로그인 : 이수의","서버 : 192.0.2.10"],"이수의",""),(["김원장님"],"김원장","v"),(["홍길동 원장님"],"홍길동","v"),
 (["홍길동(수의사)"],"홍길동","v"),(["박 간 호","2026 년 12 월 24 일"],"박간호","n"),(["사용자:홍길동 | 접속서버:본원 | 2026-12-24 (목)"],"홍길동",""),(["사용자 홍길동","담당 김철수"],"홍길동",""),([],"",""),(["CAPS","NUM","오후 3:20"],"",""),(["원장님","NUM"],"",""),(["vet01","NUM"],"vet01","v"),
 (["kimdh","CAPS","NUM","Ver 3.1"],"kimdh",""),(["대기중","연결됨"],"",""),(["입원 12","호텔 3","홍길동"],"홍길동",""),(["홍길동","김철수"],"","")]
# ⭐ 실제 인투벳 맨 아래 줄 모양 (12/26 화면으로 확인 · 이름은 가짜): 이름 오른쪽에 '로그인' 단추와 미수·보험·예치 칸이 있음 → 예전엔 '미수'를 로그인한 사람으로 골랐음
AT="2026년 12월 26일 13시 42분 48초에 로그인";SIDE=["로그인","미수 보험","예치"]
REAL=[("칸마다 글자 값 · 등록한 직원",["1진료실","박간호 님 - "+AT,*SIDE],"박간호","n"),("한 줄로 이어 읽음 · 등록한 직원",[f"1진료실 박간호 님 - {AT} 로그인 미수 보험 예치"],"박간호","n"),("글자 인식이 띄어 읽음 · 등록한 직원",["1 진료실 박 간 호 님 - 2026 년 12 월 26 일 13 시 42 분 48 초 에 로그인 로그인 미수 보험 예치"],"박간호","n"),
 ("칸마다 글자 값 · 처음 보는 이름",["1진료실","홍길동 님 - "+AT,*SIDE],"홍길동",""),("한 줄로 이어 읽음 · 처음 보는 이름",[f"1진료실 홍길동 님 - {AT} 로그인 미수 보험 예치"],"홍길동",""),("글자 인식이 이름을 가름",["1진료실 홍 길동 님 - "+AT],"홍길동",""),("글자 인식이 이름 끝을 가름",["1진료실 홍길 동 님 - "+AT],"홍길동",""),
 ("겹쳐 자른 두 줄 · 뒤 줄은 이름이 잘림",["1진료실 홍길동 님 - 2026년 12월","길동 님 - "+AT+" 로그인 미수 보험 예치"],"홍길동",""),("날짜 줄이 떨어져 읽힘",["1진료실 홍길동 님","- "+AT,"로그인 미수 보험"],"홍길동",""),("님을 못 읽음",["1진료실 홍길동 - "+AT+" 로그인 미수"],"홍길동",""),
 ("직함이 붙음",["1진료실","홍길동 원장님 - "+AT,*SIDE],"홍길동","v"),("영문 아이디",["1진료실","vet01 님 - "+AT,*SIDE],"vet01","v"),("로그인 안 한 상태",["1진료실",*SIDE],"",""),("로그인 안 한 상태 · 한 줄",["1진료실 로그인 미수 보험 예치"],"",""),("이름 없는 날짜 줄",["2026년 12월 26일 토요일","1진료실",*SIDE],"",""),("보호자님은 이름이 아님",["보호자님 2026년 12월 예약",*SIDE],"","")]
KIND=[("메모 · 드레싱 교체함","nurse"),("BT · 38.5°C / HR · 120 bpm","nurse"),("메모 · 5mL/hr 로 변경","nurse"),("구토/특이사항 · 노란 거품","nurse"),("🍽 k/d 습식 40g 줌 → 3/4 먹음 · 박간호","nurse"),("🤮 구토 1회 · 박간호","nurse"),("🚫 NPO ~09:00 시작 · 박간호","nurse"),("체중 5 → 5.2kg (1진료실)","nurse"),("✓ 수액 확인 · 처치: 박간호","nurse"),
 ("⏱ 체온 측정 간격 4h → 6h · 박간호","nurse"),("✓ 아목시클라브 정 PO 12.5 mg/kg · 0.5정 (BID) · 처치: 박간호","nurse"),("✓ 세포탁심 IV 30 mg/kg · 0.9 mL (BID) · 처치: 박간호","vet"),("✓ 복부 초음파 · 처치: 김수의","vet"),("💊 약 안전 확인: ⚠ 경구약 같이 쓰면 위험 · 김수의","vet"),("📄 퇴원 안내문 확인: 김수의 · 재검 통증 재평가","vet"),
 ("💉 마취 종료 · 스케일링 (60분) · 약물 5건 · HR 90~120","vet"),("수액 처방 (체중 5kg) · 하트만 20 mL/h","vet"),
 ("✓ 💧 새 수액 백 500mL 걸음 (20mL/h) · 처치: 박간호","vet"),("✓ 💧 수액 속도 12 → 20mL/h (남은 양 320mL) · 처치: 박간호","vet"),("✓ 피하수액 150mL · 처치: 박간호","vet"),("✓ 메토클로프라미드 CRI 0.4mL/h (2mg/kg/일 · 하루 10mL) · 처치: 박간호","vet"),
 ("✓ 💧 수액 확인 · 하트만(LRS) 500mL 20mL/h + KCl 5mL(20mEq/L) · 처치: 박간호","nurse"),("✓ 🧪 CRI 확인 · 도부타민 CRI 3mL/h (5mcg/kg/min · 0.5mg/mL) · 처치: 박간호","nurse"),("✓ 수액 라인 확인 · 처치: 박간호","nurse"),("메모 · 수액 5mL/h로 변경","nurse"),
 ("처치표 수정: 경구약 PO · 메트로니다졸 1/4정 (BID) → 경구약 PO · 메트로니다졸 1/2정 (BID) · 김수의","vet"),("체중 변경으로 용량 수정: 💧 수액 확인 · 하트만(LRS) 500mL 12.5mL/h → 💧 수액 확인 · 하트만(LRS) 500mL 13mL/h · 박간호","vet"),("[사전 문진 #12] 구름 - 상태: 대변 설사 - 사료·간식: k/d","vet"),("체중 변경으로 용량 수정: 세포탁심 IV 30 mg/kg · 0.9 mL → 세포탁심 IV 30 mg/kg · 1 mL","vet")]
# 채팅창(항상 위 작은 창)·클립보드·화면 읽기 프로그램 흉내
FAKE="""(pip)=>{window.KB={v:'',log:[],win:'인투벳'};
 /* 프로그램 부르기(sbplan://·sbintovet://)는 적기만 함: 진짜로 열면 크롬이 '열까요?' 창을 띄워 마우스가 막힘 */
 const NO=W=>{const D=W.Document.prototype,o=D.createElement;D.createElement=function(t){const el=o.apply(this,arguments);if(String(t).toLowerCase()==='iframe')Object.defineProperty(el,'src',{set(v){if(/^sb/.test(v))KB.log.push(v);else this.setAttribute('src',v)}});return el}};NO(window);const mk=()=>({readText:async()=>KB.v,writeText:async t=>{if(KB.fail){throw new Error('no focus')}KB.v=String(t);KB.log.push(KB.v.slice(0,40))},write:async()=>{}});
 Object.defineProperty(navigator,'clipboard',{value:mk(),configurable:true});FC.pip=null;
 if(pip){const f=document.createElement('iframe');f.style.cssText='position:fixed;left:0;bottom:0;width:340px;height:440px';document.body.appendChild(f);const d=f.contentDocument;d.head.innerHTML='<style>'+[...document.querySelectorAll('style')].map(s=>s.textContent).join('')+'</style>';NO(f.contentWindow);d.hasFocus=()=>true;document.hasFocus=()=>false;FC.pip={document:d,navigator:{clipboard:mk()},close(){},closed:false,outerWidth:340,outerHeight:440,screenX:0,screenY:0}}
 else document.hasFocus=()=>true;
 window.card=()=>{const c=document.getElementById('chCard')||(FC.pip&&FC.pip.document.getElementById('chCard'));return c?c.innerText.replace(/\\s+/g,' ').trim():''};
 window.tapc=s=>{const c=(document.getElementById('chCard')||FC.pip.document.getElementById('chCard')).querySelector(s);c.click()};
 /* 🧾 누르기 → 프로그램이 결과를 넣고 답을 기다림 */
 window.iv=async(o)=>{KB.v=o.prev==null?'원래 글':o.prev;KB.log=[];KB.ans='';KB.win='?';const go=chartGo(),z=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<50&&!KB.v.startsWith('SBMODE:id');i++)await z(20);const q=KB.v;await z(60);
  const j={v:o.v||2,t:Date.now(),rows:[],err:o.err||'IDONLY',id:o.err?undefined:1,pet:o.pet,nums:o.nums};if(/\\+u/.test(q)&&j.v>1){j.bot=o.bot||[];j.bn=o.bo?o.bn:j.bot.length;if(o.bo)j.bo=1}KB.v='SBPLAN:'+JSON.stringify(j);
  if(/\\+copy/.test(q)&&j.v>1&&j.id){for(let i=0;i<70;i++){await z(50);if(KB.v.startsWith('SBPLAN:'))continue;if(KB.v.startsWith('SBMODE:')){KB.ans=KB.v;KB.win=KB.v.slice(7,11);KB.v=KB.v.slice(KB.v.indexOf('|')+1)}else KB.win='인투벳';break}}else KB.win='케어노트';
  await go;await z(250);return {q,ans:KB.ans,win:KB.win,clip:KB.v,card:card(),toast:document.getElementById('toast').textContent,pip:!!(FC.pip&&FC.pip.document.getElementById('chCard'))}}}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        async def openp(db_extra=None,pip=1,name='1진료실 PC',**dev):
            pts={"a":pt("a","구름","8985",V+N),"b":pt("b","보리","20037",V+N),"c":pt("c","콩이","301",V)}
            if db_extra: pts.update(db_extra)
            DB.clear();DB.update({"admins":{},"devices":{"UIDtest99ZZ":{"name":name,"ok":True,**dev}},"rooms":{"songpa-baro-care":{"staff":{"list":["김수의","박간호","최테크"],"role":{"김수의":"v","vet01":"v"}},"care_patients":pts}}})
            ctx=await b.new_context(viewport={'width':1300,'height':900},locale='ko-KR',user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
            await pg.goto('file:///home/claude/songpabaro-care/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2300);await pg.evaluate(FAKE,pip);return ctx,pg
        room=lambda:DB['rooms']['songpa-baro-care']
        cnt=lambda pg,i:pg.evaluate("i=>{const p=find('care',i);return ['vet','nurse','all'].map(k=>careRows(p,'new',k).length)}",i)
        c,pg=await openp()
        print('── 이름 찾기 · 기록 나누기')
        for bot,n,r in LOGIN:
            x=await pg.evaluate("b=>{const l=ivLogin({bot:b});return [l.n,l.r,l.pick]}",bot)
            if x[:2]!=[n,r]: ck(f'이름 찾기 {bot}',False,x)
        ck(f'맨 아래 줄 글자 {len(LOGIN)}가지 모양에서 이름을 찾거나, 없으면 없다고 함',not errs)
        # 🔑 등록한 직원 이름이 먼저: 오른쪽 칸의 다른 3글자를 이름으로 읽지 않음
        for bot,n,r in [(["가나다"," 박간호 "],"박간호","n"),(["박간호 | 가나다"],"박간호","n"),(["박간호가나다"],"박간호","n"),(["가나다","김수의"],"김수의","v"),(["김 수 의","가나다","라마바"],"김수의","v"),(["박간 호 가나다 NUM"],"박간호","n"),(["가 나 다 박 간 호"],"박간호","n"),(["박간호","박간호 김수의"],"","")]:
            x=await pg.evaluate("b=>{const l=ivLogin({bot:b});return [l.n,l.r]}",bot);ck(f'등록한 이름 우선 {bot}',x==[n,r],x)
        x=await pg.evaluate("b=>{const l=ivLogin({bot:b});return [l.n,l.pick]}",["박간호","김수의","가나다"]);ck('등록한 이름이 둘이면 그 둘 중에서만 고름',x==['',['김수의','박간호']],x)
        LG="b=>{const l=ivLogin({bot:b});return [l.n,l.r,l.pick]}"
        for t,bot,n,r in REAL: x=await pg.evaluate(LG,bot);ck(f'실제 줄 모양 · {t} → {n or "(없음)"}',x==[n,r,[]],x)
        await pg.evaluate("()=>stfPut('role','미수','n')")   # 예전에 '미수'를 간호사로 답해 모든 PC에 저장돼 있어도
        x=[await pg.evaluate(LG,b) for b in (REAL[4][1],REAL[12][1],REAL[13][1])];ck("예전에 '미수'를 사람으로 답해 뒀어도 이름으로 안 씀",[y[0] for y in x]==['홍길동','',''],x);await pg.evaluate("()=>stfPut('role','미수',null)")
        await pg.evaluate("()=>localStorage.removeItem('ivocr')");r=await pg.evaluate("o=>iv(o)",{"pet":"구름","nums":["8985"],"bot":["1진료실","박간호 님 - "+AT,*SIDE]})
        ck('실제 줄 모양에서 바로 그 사람 몫만 복사 · 글자 인식은 안 켬','박간호(간호사) 로그인 기준' in r['card'] and r['clip'].startswith('[IntoVet 입원/간호 기록') and await pg.evaluate("()=>localStorage.getItem('ivocr')") is None,(r['card'],r['clip'][:60]))
        r=await pg.evaluate("o=>iv(o)",{"pet":"보리","nums":["20037"],"bot":["1진료실","홍길동 님 - "+AT,*SIDE]});ck('처음 보는 이름은 그 이름 하나만 물어봄(옆 칸 글자는 안 나옴)','‘홍길동’' in r['card'] and '미수' not in r['card'] and await pg.evaluate("()=>localStorage.getItem('ivocr')") is None,r['card'])
        await pg.evaluate("()=>tapc('[data-v=no]')");await pg.wait_for_timeout(300);r=await pg.evaluate("o=>iv(o)",{"pet":"보리","nums":["20037"],"bot":["1진료실","홍길동 님 - "+AT,*SIDE]});ck("'로그인 이름이 아니에요'라고 답하면 다시 안 물음",'이 사람은?' not in r['card'] and room()['staff'].get('not')=={'홍길동':1},(r['card'],room()['staff'].get('not')))
        x=await pg.evaluate(LG,REAL[0][1]);ck('등록한 직원은 그 목록에 있어도 읽음',(await pg.evaluate("()=>stfPut('not','박간호',1)")) is None and await pg.evaluate(LG,REAL[0][1])==['박간호','n',[]],x);await pg.evaluate("()=>{stfPut('not','박간호',null);stfPut('not','홍길동',null)}")
        await pg.evaluate("()=>localStorage.setItem('ivocr','1')");await pg.evaluate("()=>{cpUndo('a')}");await pg.evaluate("o=>iv(o)",{"pet":"구름","nums":["8985"],"bot":["1진료실","홍길동 님 - "+AT,"1진료실 홍길동 님 - "+AT],"bo":1,"bn":2});ck('칸 글자 값만으로 읽히면 글자 인식을 끔(1초쯤 빨라짐)',await pg.evaluate("()=>localStorage.getItem('ivocr')") is None)
        await c.close();c,pg=await openp()
        await pg.evaluate("()=>localStorage.removeItem('ivocr')")
        await pg.evaluate("o=>iv(o)",{"pet":"구름","nums":["8985"],"bot":["가나다"]})
        ck('등록한 이름이 안 읽히면 다음부터 그 줄을 글자 인식으로',await pg.evaluate("()=>localStorage.getItem('ivocr')")=='1')
        await c.close();c,pg=await openp();await pg.evaluate("()=>localStorage.setItem('ivocr','1')")
        r=await pg.evaluate("o=>iv(o)",{"pet":"구름","nums":["8985"],"bot":["가나다","박 간 호"],"bo":1,"bn":1})
        ck('글자 인식으로 앞의 이름을 읽으면 그 사람 몫을 복사하고 계속 글자 인식',r['q'].endswith('+u+ocr+copy') and '박간호(간호사) 로그인 기준' in r['card'] and await pg.evaluate("()=>localStorage.getItem('ivocr')")=='1',(r['q'],r['card']))
        # 예전에 엉뚱한 글자를 간호사로 답해 둔 경우: 이름이 읽히면 이름이 먼저, 🔑 에서 지울 수도 있음
        await pg.evaluate("()=>stfPut('role','가나다','v')")
        x=await pg.evaluate("()=>{const l=ivLogin({bot:['박간호','가나다']});return [l.n,l.r]}");ck('예전에 잘못 답한 글자가 있어도 등록한 이름이 먼저',x==['박간호','n'],x)
        await pg.evaluate("o=>iv(o)",{"pet":"구름","nums":["8985"],"bot":["가나다"],"bo":1,"bn":1})
        ck('등록한 이름이 안 읽히는 동안은 글자 인식을 끄지 않음',await pg.evaluate("()=>localStorage.getItem('ivocr')")=='1')
        await pg.evaluate("()=>ivSetOpen()");await pg.click('[data-act=lgnot]');await pg.wait_for_timeout(500)
        x=await pg.evaluate("()=>[ivLogin({bot:['가나다']}).n,ivUse(),stfG('role')['가나다']||'']");ck('🔑 이름이 아니에요 → 잘못 저장된 글자를 지움',x==['',None,''],x)
        await pg.evaluate("()=>{qls('ivu',JSON.stringify({n:'박간호',r:'n',t:Date.now()}));ivSetDraw()}");ck('등록한 직원에게는 그 버튼이 안 보임',await pg.locator('[data-act=lgnot]').count()==0)
        await c.close();c,pg=await openp()
        bad=[(t,w,k) for t,w in KIND for k in [await pg.evaluate("t=>logKind({text:t})",t)] if k!=w]
        ck(f'기록 {len(KIND)}가지가 맞는 쪽(수의 처치/간호 기록)으로 나뉨',not bad,bad)
        ck('수의사가 쓴 메모만 수의 처치 · 수의사가 잰 바이탈은 간호 기록',await pg.evaluate("()=>[logKind({text:'메모 · 심잡음 3/6',k:'v'}),logKind({text:'BT · 38.5°C',k:'v'})]")==['vet','nurse'])
        print('── 🧾 한 번에 복사 (간호사 로그인)')
        P={"pet":"구름","nums":["12","8985"]}
        r=await pg.evaluate("o=>iv(o)",{**P,"bot":["사용자 : 박간호","NUM"]})
        ck('프로그램에 로그인 이름도 읽어 달라고 함',r['q']=='SBMODE:id+u+copy',r['q'])
        ck('간호 기록 5건만 복사되고 인투벳이 앞으로',r['win']=='인투벳' and r['clip'].startswith('[IntoVet 입원/간호 기록 - 구름 (8985)]') and r['clip'].count('- [')==4 and '시각 \tHR \tRR \tT \t측정' in r['clip'] and VR(r) and '세포탁심' not in r['clip'] and '물을 잘 마심' in r['clip'] and '수액 확인' in r['clip'],r)
        ck('결과 카드가 채팅창에 뜨고 누구 기준인지·남은 수의 처치를 알려 줌',r['pip'] and '구름 · 🩺 간호 기록 새 기록 5건 복사했어요' in r['card'] and '박간호(간호사) 로그인 기준' in r['card'] and '💉 수의 처치 2건도' in r['card'],r['card'])
        ck("수의 처치는 '새 기록'에 그대로 남음",await cnt(pg,'a')==[2,0,2],await cnt(pg,'a'))
        await pg.wait_for_timeout(500);ck('서버에도 간호 쪽만 복사 표시',room()['care_patients']['a'].get('cpN2') and not room()['care_patients']['a'].get('cpV2') and not room()['care_patients']['a'].get('cpAt'),{k:v for k,v in room()['care_patients']['a'].items() if k.startswith('cp')})
        r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"]});ck('바로 또 누르면 같은 5건을 다시 복사',r['clip'].count('- [')==4 and VR(r) and '다시 복사' in r['card'] and r['win']=='인투벳',r)
        await pg.evaluate("()=>tapc('[data-ch=undo]')");await pg.wait_for_timeout(500);ck("↩ 안 붙였어요 → '새 기록'에 다시 나옴 (서버 표시도 지워짐)",await cnt(pg,'a')==[2,5,7] and not room()['care_patients']['a'].get('cpN2'),[await cnt(pg,'a'),{k:v for k,v in room()['care_patients']['a'].items() if k.startswith('cp')}])
        r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"]});await pg.evaluate("()=>tapc('[data-ch=cp][data-v=vet]')");await pg.wait_for_timeout(400)
        ck('카드에서 한 번 더 누르면 상대 쪽(수의 처치)도 복사',(await pg.evaluate("()=>KB.v")).startswith('[IntoVet 입원/수의 처치') and await cnt(pg,'a')==[0,0,0],await cnt(pg,'a'))
        await pg.evaluate("()=>{S.chLast=null}");r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"]});ck('새 기록이 없으면 알려 주고 원래 클립보드 내용을 돌려놓음 · 창은 그대로',r['clip']=='원래 글' and r['win']=='stay' and '새 기록이 없어요' in r['card'],r)
        # 🔔 인투벳 위 알림(12/28 · 새 프로그램 v3): 이유를 답에 붙여 보내고, 채팅창이 접혀 있어도 케어 노트 큰 창을 부르지 않음
        ck('예전 프로그램(v2)에는 예전처럼 답함(알림 글 없음)',r['ans']=='SBMODE:stay|원래 글',r['ans'])
        await pg.evaluate("()=>{S.chLast=null}");r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"],"v":3});ck('새 기록이 없으면 이유를 알림으로 · 원래 클립보드는 그대로',r['ans'].startswith('SBMODE:stay;구름 · 🩺 간호 기록 새 기록이 없어요¶') and '까지 복사했어요' in r['ans'] and r['ans'].endswith('|원래 글') and r['clip']=='원래 글',r)
        r=await pg.evaluate("o=>iv(o)",{"pet":"없는아이","nums":["99999"],"bot":["박간호"],"v":3});ck('못 찾은 환축도 알림으로',r['ans'].startswith('SBMODE:stay;없는아이 · 케어 노트에서 못 찾았어요¶') and r['clip']=='원래 글',r)
        await pg.evaluate("()=>{FC.pmin=true;S.chLast=null}");r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"],"v":3});ck('채팅창이 접혀 있어도 큰 창을 안 부름(새 프로그램)',r['win']=='stay',r)
        r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"]});ck('접혀 있고 예전 프로그램이면 큰 창에서 알려 줌',r['win']=='show',r)
        r=await pg.evaluate("o=>iv(o)",{"pet":"보리","nums":["20037"],"bot":["나처음"],"v":3});ck('접혀 있을 때 처음 보는 이름을 물어야 하면 큰 창을 보여 줌',r['win']=='show',r);await pg.evaluate("()=>{FC.pmin=false;chCard('')}")
        x=await pg.evaluate("async()=>{await new Promise(r=>setTimeout(r,1700));/* 앞에서 누른 것의 뒷정리가 끝난 뒤 */S.chartPrev='원래';chartBack({w:1,v:3},0,'가|나\\n다¶라');const a=KB.v;await new Promise(r=>setTimeout(r,1800));return [a,KB.v]}");ck('프로그램이 답을 못 받아도 앱이 1.5초 뒤 원래 클립보드로 되돌림 · 알림 글의 구분 글자는 바꿈',x==['SBMODE:stay;가/나/다¶라|원래','원래'],x)
        print('── 수의사 로그인 · 처음 보는 이름')
        Q={"pet":"보리","nums":["20037"]}
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["김수의","NUM"]});ck('수의사 로그인이면 수의 처치 2건만',r['clip'].startswith('[IntoVet 입원/수의 처치 - 보리') and r['clip'].count('- [')==2 and await cnt(pg,'b')==[0,5,5],r)
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["홍길동","NUM"]});ck('처음 보는 이름은 복사하지 않고 한 번 물어봄 · 클립보드는 원래대로',"‘홍길동’" in r['card'] and r['clip']=='원래 글' and r['win']=='stay' and await cnt(pg,'b')==[0,5,5],r)
        await pg.evaluate("()=>tapc('[data-v=n]')");await pg.wait_for_timeout(500);ck('간호사를 고르면 바로 간호 기록이 복사되고, 모든 PC가 같이 기억(서버 저장)',(await pg.evaluate("()=>KB.v")).startswith('[IntoVet 입원/간호 기록 - 보리') and room()['staff'].get('role',{}).get('홍길동')=='n' and room()['staff']['list']==["김수의","박간호","최테크"],room()['staff'])
        await pg.evaluate("()=>cpUndo('b')");r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["홍길동","NUM"]});ck('다음부터는 안 묻고 바로 복사',r['win']=='인투벳' and '홍길동(간호사)' in r['card'],r['card'])
        await pg.evaluate("()=>{cpUndo('b')}");r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["강원장","정하늘"]});ck('이름이 여럿이면 고르게 함','강원장' in r['card'] and '정하늘' in r['card'],r['card'])
        await pg.evaluate("()=>tapc('[data-v=\"정하늘\"]')");await pg.wait_for_timeout(200);c1=await pg.evaluate("()=>card()");await pg.evaluate("()=>tapc('[data-v=v]')");await pg.wait_for_timeout(400)
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["강원장","정하늘"]});ck('고른 뒤에는 늘 보이는 다른 이름(원장님)에 안 흔들림','‘정하늘’' in c1 and '정하늘(수의사)' in r['card'] and room()['staff'].get('not')=={'강원장':1},[c1,r['card'],room()['staff'].get('not')])
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["강원장","강원장"]});ck('그 이름이 두 번 보이면 그 사람이 로그인한 것',"강원장(수의사)" in r['card'],r['card'])
        print('── 안전')
        # 앞에서 누른 🧾의 뒷정리(1.5초 뒤 원래 클립보드 되돌리기)가 그 사이 또 누른 🧾의 요청을 지우면, 인투벳 프로그램이 무엇을 읽을지 모름
        x=await pg.evaluate("""async o=>{const st=window.setTimeout,z=ms=>new Promise(r=>st(r,ms));let t0=0;S.chLast=null;window.setTimeout=(f,t,...a)=>{if(t===1500&&/SBMODE/.test(String(f)))t0=performance.now();return st(f,t,...a)};const r=await iv(o);window.setTimeout=st;
          await z(Math.max(0,t0+1300-performance.now()));KB.v='원래 글';const go=chartGo();await z(500);const q=KB.v;KB.v='SBPLAN:'+JSON.stringify({v:2,t:Date.now(),rows:[],err:'novet'});await go;await z(100);return [t0>0,r.card,q,KB.v]}""",{**P,"bot":["박간호"]})
        ck('결과가 나온 뒤 곧바로 🧾를 또 눌러도 새 요청이 안 지워짐',x[0] and '새 기록이 없어요' in x[1] and x[2].startswith('SBMODE:id') and x[3]=='원래 글',x)
        await pg.evaluate("()=>{const p=find('care','c');p.cpV2=undefined}")
        r=await pg.evaluate("o=>iv(o)",{"pet":"다른애","nums":["301"],"bot":["김수의"]});ck('번호는 맞는데 이름이 다르면 복사하지 않음',r['clip']=='원래 글' and await cnt(pg,'c')==[2,0,2] and '못 찾았어요' in r['toast'],r)
        r=await pg.evaluate("o=>iv(o)",{"pet":"","nums":["301"],"bot":["김수의"]});ck('이름을 못 읽었으면 바로 복사하지 않고 보드를 열어 확인하게 함',r['clip']=='원래 글' and await cnt(pg,'c')==[2,0,2] and r['win']=='show' and await pg.evaluate("()=>S.pc&&S.pcSel==='c'"),r)
        r=await pg.evaluate("o=>iv(o)",{"pet":"콩이","nums":["301"],"err":"min"});ck('인투벳이 최소화돼 있으면 알려 주고 클립보드를 돌려놓음',r['clip']=='원래 글' and '최소화' in r['toast'],r)
        await pg.evaluate("()=>{KB.fail=0;const w=CB;let n=0;const c=FC.pip.navigator.clipboard,o=c.writeText;c.writeText=async t=>{if(/^\\[IntoVet/.test(t)&&!n++)throw new Error('focus');return o(t)};FC.pip.document.execCommand=()=>false}")
        r=await pg.evaluate("o=>iv(o)",{"pet":"콩이","nums":["301"],"bot":["김수의"]});x=await cnt(pg,'c');ck("복사가 막히면 '복사함'으로 표시하지 않고 누를 버튼을 보여 줌",x==[2,0,2] and '복사하지 못했어요' in r['card'],[x,r['card']])
        await pg.evaluate("()=>tapc('[data-ch=cp]')");await pg.wait_for_timeout(300);ck('그 버튼을 누르면 복사됨',await cnt(pg,'c')==[0,0,0] and (await pg.evaluate("()=>KB.v")).startswith('[IntoVet 입원/수의 처치 - 콩이'))
        await c.close()
        print('── 못 읽을 때 · 예전 프로그램 · 이 PC 고정')
        c,pg=await openp()
        r=await pg.evaluate("o=>iv(o)",{**P,"bot":["NUM"]});ck('로그인 이름을 못 읽으면 이 PC가 마지막에 고른 범위(처음엔 전체)로 복사',r['clip'].count('- [')==6 and VR(r) and '■ 수의 처치' in r['clip'] and '마지막에 고른 범위' in r['card'],r)
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["NUM","박 간 호"],"bn":1,"bo":1});ck('다음번엔 글자 인식까지 해 달라고 하고(+ocr), 읽히면 그 사람 기준',r['q']=='SBMODE:id+u+ocr+copy' and '박간호(간호사)' in r['card'],r)
        await pg.evaluate("()=>{cpUndo('b')}");r=await pg.evaluate("o=>iv(o)",{**Q,"v":1});ck('아직 예전 프로그램인 PC는 예전처럼 보드만 열고(복사 안 함) 다음번부터 바로 복사된다고 알려 줌',r['clip']=='원래 글' and '다음번 🧾부터' in r['toast'] and await cnt(pg,'b')==[2,5,7] and await pg.evaluate("()=>S.pc&&S.pcSel==='b'"),r)
        await pg.evaluate("()=>{S.ivL={n:'',r:'',pick:[],raw:['NUM'],boe:'noocr'};ivSetOpen()}");tx=await pg.inner_text('#lgS');ck('🔑 창에서 맨 아래 칸에서 읽은 글자와 못 읽은 이유를 볼 수 있음','읽은 글자: NUM' in tx and 'noocr' in tx,tx);await pg.click('[data-act=lgfix][data-v=nurse]')
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["김수의"]});ck('이 PC는 항상 간호 기록 → 수의사로 로그인돼 있어도 간호 기록만 · 이름은 읽지 않음',r['q']=='SBMODE:id+copy' and r['clip'].startswith('[IntoVet 입원/간호 기록') and '이 PC는 항상 🩺 간호 기록' in r['card'],r)
        await pg.evaluate("()=>{qls('ivfix',null);qls('chartMode2','copy');cpUndo('b')}")
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["김수의"]});ck("'보드만'이면 복사하지 않고, 보드가 로그인한 사람 범위로 열림",r['q']=='SBMODE:id+u+ocr' and r['clip']=='원래 글' and await cnt(pg,'b')==[2,5,7] and await pg.evaluate("()=>[S.pcSel,S.pcSc]")==['b','vet'],[r,await pg.evaluate("()=>[S.pcSel,S.pcSc]")])
        ck('보드에 누구 기준인지 보임','김수의' in await pg.inner_text('.ivln') and '수의사' in await pg.inner_text('.ivln'),await pg.inner_text('.ivln'))
        await pg.evaluate("()=>pcCopy('new')");await pg.wait_for_timeout(300);await pg.click('[data-act=cpundo]');await pg.wait_for_timeout(200);ck('보드에서 복사한 것도 ↩ 안 붙였어요로 되돌림',await cnt(pg,'b')==[2,5,7],await cnt(pg,'b'))
        await pg.evaluate("()=>{qls('chartMode2','auto');qls('ivjump','0')}");r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["박간호"]});ck("'복사하면 인투벳으로'를 끈 PC는 복사만 하고 창은 안 바꿈",r['q']=='SBMODE:id+u+ocr' and r['win']=='케어노트' and r['clip'].count('- [')==4 and VR(r),r)
        await c.close()
        print('── 채팅창을 안 띄운 PC · 직원 구분 설정')
        c,pg=await openp(pip=0,vet=False);r=await pg.evaluate("o=>iv(o)",{**P,"bot":["박간호"]});ck('큰 화면에서는 복사 보드가 그 환축으로 열리고 결과가 보드에 뜸',r['win']=='인투벳' and r['card']=='' and '5건 복사했어요' in r['toast'] and await pg.evaluate("()=>S.pcSel==='a'&&!!document.querySelector('.pcok')"),r)
        bd=await pg.evaluate("()=>[...document.querySelectorAll('.pcr')].map(b=>[b.dataset.id,(b.querySelector('.pcnew')||{}).textContent||''])");ck("목록의 '새 N'은 내 몫 기준 → 간호 기록을 옮긴 환축은 표시가 없어져 다음 환축이 보임",dict(bd).get('a')=='' and dict(bd).get('b')=='새 5' and dict(bd).get('c')=='',bd)
        r=await pg.evaluate("o=>iv(o)",{**Q,"bot":["나그네"]});ck('물어볼 때는 케어 노트 창을 앞으로',r['win']=='show' and '‘나그네’' in r['card'],r)
        await pg.evaluate("()=>{S.adm=true;qsRender();document.getElementById('qs').classList.add('open');document.querySelector('.admsec').open=true}")
        await pg.click('[data-act=stfrole][data-v="최테크"]');await pg.click('[data-act=stfrole][data-v="박간호"]');await pg.wait_for_timeout(200);await pg.fill('#staffIn','김수의, 박간호, 최테크, 윤하나');await pg.click('[data-act=staffsave]');await pg.wait_for_timeout(500)
        s=room()['staff'];ck('⚙ 직원 이름을 눌러 수의사/간호사를 바꾸고, 이름 목록을 다시 저장해도 구분이 안 지워짐',s['list']==['김수의','박간호','최테크','윤하나'] and s['role'].get('최테크')=='v' and s['role'].get('박간호')=='v' and s['role'].get('김수의')=='v',s)
        await c.close()
        print('── 메모는 쓴 사람 기준')
        async def memo(pg,tx):
            await pg.evaluate("t=>{const d=getDraft('a');d.f={};d.memo=t;const n=document.getElementById('note-a');if(n)n.value=t;commitDraft('a')}",tx);await pg.wait_for_timeout(250);return await pg.evaluate("t=>{const l=find('care','a').logs.find(l=>l.text.includes(t));return [l.k||'',logKind(l)]}",tx)
        c,pg=await openp(name='처치실 PC',shared=True);await pg.evaluate("()=>{S.devShared=true;S.who={n:'김수의',t:Date.now()}}");x=await memo(pg,'심잡음 들림');await pg.evaluate("()=>{S.who={n:'박간호',t:Date.now()}}");y=await memo(pg,'물 갈아 줌')
        ck('여럿이 쓰는 기기: 고른 이름이 수의사면 수의 처치, 간호사면 간호 기록',x==['v','vet'] and y==['','nurse'],[x,y]);await c.close()
        c,pg=await openp(name='김수의 폰');x=await memo(pg,'복부 통증 없음');await c.close();c,pg=await openp(name='입원실 태블릿');y=await memo(pg,'패드 갈아 줌');await c.close();c,pg=await openp(name='2진료실 PC',vet=True);z=await memo(pg,'봉합 부위 깨끗');await c.close()
        ck('혼자 쓰는 기기: 기기 이름에 든 사람 → 🩺 수의사 기기 순서로 봄, 나머지는 간호 기록',x==['v','vet'] and y==['','nurse'] and z==['v','vet'],[x,y,z])
        print('── 예전 버전이 남긴 복사 표시와 섞일 때')
        t=lambda h:NOW-int(h*H);m1=lg(5,"메모 · 아침 메모");m2=lg(2,"메모 · 점심 메모");f1=lg(4.5,"🍽 k/d 캔 줌 · 박간호");v1=lg(5.2,"✓ 세포탁심 IV 30 mg/kg · 0.9 mL (BID) · 처치: 박간호");b1=lg(4.8,"✓ 바이탈 HR 120 · 처치: 박간호")
        # 예전 버전: 메모·식이는 '수의' 쪽이었음 → d는 간호만 3시간 전에 복사(메모·식이는 아직 안 옮김), e는 수의만 3시간 전에 복사(메모·식이도 옮겼음)
        c,pg=await openp({"d":pt("d","두부","77001",[m1,m2,f1,v1,b1],cpN=t(3)),"e":pt("e","라떼","77002",[m1,m2,f1,v1,b1],cpV=t(3))})
        x=await pg.evaluate("()=>['d','e'].map(i=>['vet','nurse'].map(k=>careRows(find('care',i),'new',k).map(l=>l.text.slice(0,9))))")
        ck('간호만 복사했던 환축: 그때 안 옮긴 메모·식이가 안 사라짐(간호 새 기록에 나옴)',x[0]==[['✓ 세포탁심 IV'[:9]],['메모 · 아침 메','🍽 k/d 캔 줌'[:9],'메모 · 점심 메'][:3]] or (len(x[0][0])==1 and len(x[0][1])==3),x[0])
        ck('수의만 복사했던 환축: 이미 옮긴 메모·식이가 다시 안 나옴',x[1][0]==[] and len(x[1][1])==2 and not any('아침' in s or 'k/d' in s for s in x[1][1]),x[1])
        await pg.evaluate("()=>copyCare(find('care','d'),'new','nurse')");await pg.wait_for_timeout(500);d=room()['care_patients']['d'];ck('새 버전에서 간호 기록을 복사하면 메모·식이까지 옮긴 것으로 · 예전 화면용 표시도 같이',await cnt(pg,'d')==[1,0,1] and d.get('cpN2') and d.get('cpN')==d.get('cpN2'),[await cnt(pg,'d'),d.get('cpN'),d.get('cpN2')])
        await pg.evaluate("()=>copyCare(find('care','e'),'new','vet')");await pg.wait_for_timeout(400);e=room()['care_patients']['e'];ck('안 옮긴 점심 메모가 있으면 예전 화면용 수의 표시는 남기지 않음(예전 화면에서 사라지지 않게)',await cnt(pg,'e')==[0,2,2] and e.get('cpV')==t(3),[await cnt(pg,'e'),e.get('cpV')==t(3)])
        # 복사한 뒤 식이 줄이 바뀌면(먹은 양) 새 줄로 다시 나옴
        n=await pg.evaluate("()=>{const p=find('care','d'),t=Date.now()-3e6;p.feed=[{id:'f1',t,food:'k/d',amt:'1캔',by:'박간호'}];feLogUp(p,p.feed[0]);const a=careRows(p,'new','nurse').length;cpMark(p,'nurse',careRows(p,'new','nurse'));const b=careRows(p,'new','nurse').length;p.feed[0].eat={v:'all',t:Date.now(),by:'박간호'};feLogUp(p,p.feed[0]);return [a,b,careRows(p,'new','nurse').length,p.logs.filter(l=>/^🍽 k\\/d 1캔/.test(l.text)).length]}")
        ck('이미 옮긴 식이 줄에 먹은 양을 적으면 새 기록에 다시 나옴(줄은 하나만)',n==[1,0,1,1],n)
        await c.close()
        print('── 중간중간 붙일 때: 이어 붙이기 (덮어쓰면 앞 기록이 사라지므로)')
        c,pg=await openp();R={"pet":"구름","nums":["8985"],"bot":["박간호"]};hd=lambda r:r['clip'].split('\n')[0]
        add=lambda tx:pg.evaluate("t=>{const p=find('care','a'),n=Date.now();p.logs.unshift({id:'l'+n+'n'+p.logs.length,time:hhmm(n),d:todayStr(),at:n,text:t})}",tx)
        r=await pg.evaluate("o=>iv(o)",R);ck('그날 첫 복사는 맨 위에 구분·병명까지 모두',hd(r)=='[IntoVet 입원/간호 기록 - 구름 (8985)]' and '\n구분: ' in r['clip'] and '\n병명: ' in r['clip'] and '인투벳 차트 칸에 Ctrl+V' in r['card'],r)
        await add('🤮 구토 1회 · 저녁 · 박간호');r=await pg.evaluate("o=>iv(o)",R)
        ck('두 번째부터는 이름·번호 한 줄만 + 새로 생긴 것만',hd(r)=='[IntoVet 입원/간호 기록 - 구름 (8985)] 이어서' and '구분:' not in r['clip'] and '병명:' not in r['clip'] and '입원일:' not in r['clip'] and r['clip'].count('- [')==1 and '저녁' in r['clip'],r)
        ck("카드가 '앞에 붙인 글은 두고 그 아래에'라고 알려 줌",'새로 생긴 것만 담았어요' in r['card'] and '앞에 붙인 글은 두고 그 아래에' in r['card'],r['card'])
        k=r['clip'];r=await pg.evaluate("o=>iv(o)",R);ck('바로 또 누르면 똑같은 글을 다시 복사',r['clip']==k and '그 아래에' in r['card'],[k,r])
        await pg.evaluate("()=>tapc('[data-ch=undo]')");await pg.wait_for_timeout(200);r=await pg.evaluate("o=>iv(o)",R);ck('↩ 안 붙였어요 뒤에 다시 복사해도 이어 붙이는 글(앞 글은 이미 붙였으므로)',r['clip']==k,r)
        r=await pg.evaluate("o=>iv(o)",{**R,"bot":["김수의"]});ck('같은 날이라도 수의 처치를 처음 옮길 때는 구분·병명까지 모두',hd(r).endswith('수의 처치 - 구름 (8985)]') and '병명:' in r['clip'],r)
        r=await pg.evaluate("()=>{const p=find('care','a'),y=new Date().setHours(0,0,0,0)-6e4;['cpAt','cpV','cpN','cpV2','cpN2'].forEach(k=>{if(p[k])p[k]=y});return [cpCont(p,'nurse'),cpCont(p,'vet')]}");ck('다음 날 첫 복사는 다시 모두',r==[False,False],r)
        await c.close();c,pg=await openp(pip=0,name='원장실 PC');await pg.evaluate("()=>{S.pcSc='nurse';pcOpen();pcPick('b');pcCopy('new')}");await pg.wait_for_timeout(500)
        await pg.evaluate("t=>{const p=find('care','b'),n=Date.now();p.logs.unshift({id:'l'+n+'q',time:hhmm(n),d:todayStr(),at:n,text:t});S.pcDone=null;pcRender()}",'🤮 구토 1회 · 늦은 저녁 · 박간호');a=await pg.evaluate("()=>document.querySelector('.pcpanel').innerText");await pg.evaluate("()=>pcCopy('new')");await pg.wait_for_timeout(500);x=await pg.evaluate("()=>[KB.v,document.querySelector('.pcok').innerText]")
        ck('보드도 같음: 복사 전에 알려 주고, 복사 뒤 안내와 글도 이어 붙이기',"앞에 붙인 글 아래에 이어서" in a and x[0].split('\n')[0].endswith('] 이어서') and '앞에 붙인 글은 두고 그 아래에' in x[1].replace('\n',' '),[a[:300],x])
        x=await pg.evaluate("()=>{const p=find('care','b'),k={...p};Object.defineProperty(navigator,'userAgent',{value:'Mozilla/5.0 (Linux; Android 14) Mobile',configurable:true});const r=cpCont(p,'nurse');delete navigator.userAgent;return [r,cpCont(p,'nurse')]}");ck('폰에서 복사할 때는 늘 구분·병명까지(인투벳에 이어 붙이는 글이 아닐 수 있어서)',x==[False,True],x)
        await c.close();await b.close()
    print('errors',errs)
asyncio.run(main())
