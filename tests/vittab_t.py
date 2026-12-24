# 🩺 차트에 붙이는 바이탈은 시간별 표: 시각(세로) × HR·RR·T·BP·BG(가로), 칸 사이는 탭 · 범위로 줄이지 않음
#  같은 시각에 항목별로 잰 것은 한 줄 · 새로 잰 게 한 줄뿐이면 바로 앞 측정도 · 케어 기록·지운 처치의 값도 표로 · 두 번 들어가거나 빠지는 값이 없는지
#  PC 보드 미리보기 · 처치 창 복사 · 마취 기록 · 📊 표 그림도 같은 모양
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: errs.append(n)
# 가짜 환축: 어제 22시 + 오늘 08·12·16시에 심박수·호흡수·체온(혈압은 08·16시)을 따로 걸린 처치로 잼
SETUP="""()=>{const p=find('care','h1'),H=36e5,d0=new Date();d0.setHours(0,0,0,0);const D=+d0;p.logs=[];p.tasks=[];['cpAt','cpV','cpN','cpV2','cpN2','cpK','vret','vimg','tkCopied','tkCopiedN','tkCpI'].forEach(k=>delete p[k]);
 const put=window.put=(t,text,o={})=>{const id='l'+Math.round(t)+(o.s||'');p.logs.unshift({id,time:hhmm(t),d:dStr(new Date(t)),at:t,text,...(o.l||{})});return id},mk=window.mk=n=>{const t={id:'t'+Math.random().toString(36).slice(2),name:n,due:D+30*H,every:4,h:[]};p.tasks.push(t);return t};
 const V=window.V=(t,task,v,by,c)=>{const id=put(t,`✓ ${task.name} · ${vTxt(v)}${c?' · '+chTxt(c):''} · 처치: ${by}`,{s:task.name.slice(0,1)});task.h.push({lid:id,due:t,t,by,v,...(c?{c}:{})});return id};
 const T=window.TT={hr:mk('심박수 측정'),rr:mk('호흡수 측정'),t:mk('체온 측정'),bp:mk('혈압 측정')};window.D0=D;window.HH=H;
 [[-2,118,22,38.1,null,'이간호'],[8,120,24,38.5,130,'박간호'],[12,132,28,38.9,null,'박간호'],[16,140,30,39.2,145,'이간호']].forEach(([h,a,b,c,d,by])=>{const t=D+h*H;V(t,T.hr,{hr:a},by);V(t+1,T.rr,{rr:b},by);V(t+2,T.t,{t:c},by);if(d)V(t+3,T.bp,{bp:d,cuff:3,site:'좌앞'},by)})}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        DB.clear();DB.update({"admins":{},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"푸스","species":"cat","category":"입원","chartNo":"8985","bw":"4.2","logs":[]}}}}})
        ctx=await b.new_context(viewport={'width':1500,'height':1000},locale='ko-KR',timezone_id='Asia/Seoul');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2300)
        ev=lambda s,a=None:pg.evaluate(s,a)
        body=lambda t:t.split('\n\n',1)[1]
        print('── 시간별 표')
        await ev(SETUP);t=await ev("()=>careChart(find('care','h1'),careRows(find('care','h1'),'today','nurse'),'nurse')")
        want=["시각 \tHR \tRR \tT \tBP \t측정","08:00 \t120 \t24 \t38.5 \t130 \t박간호 · BP #3·좌앞","12:00 \t132 \t28 \t38.9 \t- \t박간호","16:00 \t140 \t30 \t39.2 \t145 \t이간호 · BP #3·좌앞"]
        ck('같은 시각에 잰 심박수·호흡수·체온·혈압이 한 줄, 시각 순서대로',body(t).split('\n')[1:]==want,t)
        ck('범위(~)로 줄이지 않고 잰 값이 모두 들어감',all(x in t for x in ['120','132','140','24','28','30','38.5','38.9','39.2','130','145']) and '~' not in t,t)
        ck('탭이 사라지는 칸에 붙여도 숫자끼리 안 붙음(탭 앞에 띄어쓰기)',re.search(r'\S\t',t) is None and '08:00 120 24 38.5 130' in t.replace('\t',''),t)
        ck('안 잰 항목(혈당)은 칸을 만들지 않음','BG' not in t,t)
        t=await ev("()=>careChart(find('care','h1'),careRows(find('care','h1'),'all','nurse'),'nurse')")
        ck('여러 날이면 날짜마다 표 · 어제는 어제 표에',t.count('시각 \tHR')==2 and t.index('22:00 \t118')<t.index('08:00 \t120'),t)
        print('── 새로 잰 게 한 줄뿐일 때: 바로 앞 측정도')
        one=lambda h,re_='.':ev("([h,q])=>{const p=find('care','h1');return careChart(p,careRows(p,'all','nurse').filter(l=>l.time===h&&logDate(l)===todayStr()&&new RegExp(q).test(l.text)),'nurse')}",[h,re_])
        t=await one('16:00');ck('16시 것만 옮기면 12시 측정이 앞줄에 "이전 측정"으로',body(t).split('\n')[2:]==["12:00 \t132 \t28 \t38.9 \t- \t박간호 · 이전 측정",want[3]],t)
        t=await one('16:00','혈압');ck('혈압만 쟀으면 앞줄도 마지막 혈압(08시)을 찾아 혈압 칸만',body(t).split('\n')[1:]==["시각 \tBP \t측정","08:00 \t130 \t박간호 · BP #3·좌앞 · 이전 측정","16:00 \t145 \t이간호 · BP #3·좌앞"],t)
        t=await one('08:00');ck('앞 측정이 어제면 날짜를 적음',body(t).split('\n')[2].startswith('22:00 \t118') and re.search(r'이간호 · \d+/\d+ 이전 측정$',body(t).split('\n')[2]) is not None,t)
        await ev("()=>{window.__cp=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>{__cp.push(t)},write:async()=>{}},configurable:true})}")
        t=await ev("async()=>{const p=find('care','h1'),y=dStr(new Date(D0-2*HH));await copyCare(p,'d:'+y,'nurse');return __cp.pop()}");ck('날짜를 골라 복사하면 그 날짜 것만(앞 측정을 안 붙임)','이전 측정' not in t and t.count('\t118 ')==1,t)
        print('── 빠지거나 두 번 들어가는 값이 없는지')
        await ev("()=>{const p=find('care','h1');put(D0+11*HH,'BT · 38.7°C / HR · 126 bpm / BP · 128 mmHg (커프 #2) / 배뇨 · 정상 / 메모 · A / B 비교');put(D0+14*HH,'✓ 바이탈 HR 136 RR 29 T 39.0 · 처치: 최테크');put(D0+9*HH,'🍽 a/d 캔 1/2캔 줌 → 다 먹음 · 박간호')}")
        t=await ev("()=>careChart(find('care','h1'),careRows(find('care','h1'),'today','nurse'),'nurse')")
        ck('케어 기록에 적은 값도 표로 가고, 나머지 글은 줄로 남음','11:00 \t126 \t- \t38.7 \t128 \tBP #2' in t and '- [11:00] 배뇨 · 정상 / 메모 · A / B 비교' in t and 'BT ·' not in t,t)
        ck('처치에 값이 안 남은 기록(글만 있는 것)도 표로','14:00 \t136 \t29 \t39.0 \t- \t최테크' in t,t)
        ck('바이탈이 아닌 줄은 표 아래 그대로',t.index('- [09:00] 🍽 a/d 캔')>t.index('16:00 \t140'),t)
        t=await ev("()=>{const p=find('care','h1');p.tasks=p.tasks.filter(t=>t!==TT.rr);return careChart(p,careRows(p,'today','nurse'),'nurse')}")
        ck('처치를 지웠어도 그 기록의 값은 표에 남음',want[1] in t and want[3] in t,t)
        await ev(SETUP);t=await ev("()=>{const p=find('care','h1');V(D0+12*HH+9,TT.hr,{hr:150},'이간호');return careChart(p,careRows(p,'today','nurse'),'nurse')}")
        ck('같은 시각에 심박수를 두 번 쟀으면 두 줄(앞 값을 덮어쓰지 않음)','12:00 \t132 \t28 \t38.9' in t and '12:00 \t150 \t- \t- \t- \t이간호' in t,t)
        t=await ev("()=>{const p=find('care','h1'),g=mk('혈당 측정 (인슐린 4시간 뒤)');V(D0+13*HH,g,{bg:230},'박간호');V(D0+15*HH,TT.t,{t:39},'박간호',{'의식':'둔함'});return careChart(p,careRows(p,'today','nurse'),'nurse')}")
        ck('이름에 설명이 있는 처치는 설명을 끝 칸에 남김','13:00 \t- \t- \t- \t- \t230 \t박간호 · 혈당 측정 (인슐린 4시간 뒤)' in t,t)
        ck('값과 고른 항목을 같이 적은 처치는 값은 표, 항목은 줄로','15:00 \t- \t- \t39.0' in t and '- [15:00] ✓ 체온 측정 · 의식 둔함 · 처치: 박간호' in t,t)
        await ev(SETUP);n=await ev("""()=>{const p=find('care','h1'),n0=Date.now(),old=new Set(p.logs.map(l=>l.id));TT.hr.due=n0;TT.t.due=n0;getDraft('h1').f={bt:'38.4',hr:'124',urine:'많음'};commitDraft('h1');const L=(find('care','h1').logs||[]).filter(l=>!old.has(l.id));return [L.length,careChart(find('care','h1'),logSort(L),'nurse',true)]}""")
        ck('카드에 적은 체온·심박수가 처치표 칸에도 같이 채워지면 표에는 한 번만',n[0]==3 and n[1].count('38.4')==1 and n[1].count('124')==1 and '배뇨 · 많음' in n[1],n)
        print('── 전체 복사 · 처치 창 · 마취 · 보드 미리보기')
        await ev(SETUP);t=await ev("()=>{const p=find('care','h1');put(D0+14.5*HH,'✓ 세포탁심 IV 0.9mL (30mg/kg BID) · 처치: 박간호');return careChart(p,careRows(p,'today','all'),'split')}")
        ck('전체 복사: 표는 간호 기록 구역에만',t.count('시각 \t')==1 and t.index('■ 간호 기록')<t.index('시각 \t') and '세포탁심' in t[t.index('■ 수의 처치'):t.index('■ 간호 기록')],t)
        t=await ev("()=>{const p=find('care','h1');put(D0+12*HH+20,'✕ 드레싱 생략 · 박간호');put(D0+12*HH+30,'✓ 드레싱 · 처치: 박간호');return tkChartTxt(p,tkToday(p))}")
        ck('처치 창 복사도 바이탈은 맨 위 표 · 바이탈만 있던 시각은 따로 안 나옴 · 안 한 처치는 그대로',t.split('\n')[2:6]==want and '바이탈:' not in t and '\n08:00 · ' not in t and '\n12:00 · 박간호\n- 드레싱\n- 안 함: 드레싱' in t and '- 세포탁심 IV 0.9mL' in t,t)
        await ev("()=>{S.pcSc='nurse';S.pcMode='today';pcOpen();S.pcSel='h1';S.pcMode='today';pcRender()}");await pg.wait_for_timeout(300)
        r=await ev("()=>[...document.querySelectorAll('.pcvt tr')].map(tr=>[...tr.children].map(c=>c.textContent).join(' \\t'))");ck('보드 미리보기가 붙을 모양과 같음',r==want,r)
        t=await ev("()=>anText({name:'푸스',chartNo:'8985'},{start:D0,end:D0+HH,bw:4.2,rows:[{t:D0,hr:120,rr:12,spo2:98,etco2:40,bp:90,temp:37.5,iso:2},{t:D0+6e5,hr:110,spo2:97}]})")
        ck('마취 기록의 모니터링도 같은 표',"시각 \tHR \tRR \tSpO2 \tEtCO2 \tBP \tT \tIso\n00:00 \t120 \t12 \t98 \t40 \t90 \t37.5 \t" in t and '\n00:10 \t110 \t- \t97 \t- \t- \t- \t-' in t,t)
        print('── 📊 표 그림')
        r=await ev("()=>{const p=find('care','h1'),R=vitRows(p),G=vitMg(R);return [R.length,G.map(r=>[hhmm(r.due),r.v.hr,r.v.rr,r.v.t,r.v.bp||0,r.by]),vitNewN(p).all]}")
        ck('표 그림도 같은 시각은 한 줄(예전엔 항목마다 한 줄)',r[1][-1]==['16:00',140,30,39.2,145,'이간호'] and len(r[1])==4 and r[0]==14 and r[2]==4,r)
        r=await ev("()=>{const p=find('care','h1');vitMark(p,vitRows(p));const n0=careRows(p,'today','nurse').filter(l=>/측정/.test(l.text)).length;V(D0+16*HH+5,mk('혈당 측정'),{bg:100},'박간호');const G=vitMg(vitRows(p));return [n0,G.filter(r=>r.nw).length,G.filter(r=>r.nw)[0].v]}")
        ck('이미 그림으로 옮긴 줄과 새로 잰 것은 합치지 않음(새 줄 표시가 살아 있음)',r[0]==0 and r[1]==1 and r[2]=={'bg':100},r)
        r=await ev("()=>{const p=find('care','h1');vitMark(p,vitRows(p));return vitMg(vitRows(p)).map(r=>hhmm(r.due))}");ck('오늘 그림에 담은 어제 22시 측정이 다음 그림에도 있음(앞 그림과 바꿔 넣어도 안 빠짐)',r[0]=='22:00' and '08:00' in r and '16:00' in r,r)
        await ev(SETUP);r=await ev("()=>{const p=find('care','h1');p.cpN2=dayS(Date.now())-6e4;return vitMg(vitRows(p)).map(r=>hhmm(r.due))}");ck('어제 글로 옮긴(간호 기록만 복사) 측정은 오늘 그림에 안 들어감',r==['08:00','12:00','16:00'],r)
        await b.close()
    print('errors',errs)
asyncio.run(main())
