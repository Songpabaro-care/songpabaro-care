# 🕒 차트 시각 규칙: 처치·급여는 설정한 시각, 1시간(시간이 중요한 약은 30분) 넘게 차이 나면 뒤에 '(HH:MM 체크)' · 바이탈은 잰 시각
#  늦게 누르면 아래 줄에서 '제시간에 / 방금 / 이 시각'으로 고침 · 서버에도 남음 · 처치 창 복사·급여 기록도 같은 규칙
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
errs=[]
def ck(n,c,x=''):
    print(('PASS ' if c else 'FAIL ')+n+('' if c else f'  ← {x}'))
    if not c: errs.append(n)
# 처치 하나를 '지금에서 ago분 전 예정'으로 만들고 지금 완료 → [차트 줄 시각, 예정 시각, 지금, 글, 고치는 줄 글]
DO="""([name,ago,o])=>{const p=find('care','h1'),now=Date.now(),t={id:'t'+Math.random().toString(36).slice(2),name,due:now-ago*6e4,every:12,h:[]};p.tasks.push(t);const due=t.due;tDone(p,t.id,o||{});const h=t.h[t.h.length-1],l=(p.logs||[]).find(x=>x.id===h.lid);window.LAST={tid:t.id,lid:h.lid};return new Promise(r=>setTimeout(()=>r({time:l&&l.time,due:hhmm(due),now:hhmm(Date.now()),text:l&&l.text,bar:(document.getElementById('lateM')||{}).innerText||''}),400))}"""
GET="""()=>{const p=find('care','h1'),t=p.tasks.find(x=>x.id===LAST.tid),h=t.h.find(x=>x.lid===LAST.lid),l=p.logs.find(x=>x.id===LAST.lid);return {time:l.time,text:l.text,ht:hhmm(h.t),hp:h.p?1:0,bar:!!document.getElementById('lateM')}}"""
MARK=lambda w:r'\((?:\d+/\d+ )?\d\d:\d\d '+w+r'\)'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        DB.clear();DB.update({"admins":{},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"구름","species":"cat","category":"입원","chartNo":"8985","bw":"4.2","logs":[],"tasks":[]}}}}})
        ctx=await b.new_context(viewport={'width':1300,'height':900},locale='ko-KR',timezone_id='Asia/Seoul');pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html?screen=clinic',wait_until='domcontentloaded');await pg.wait_for_timeout(2300)
        ev=lambda s,a=None:pg.evaluate(s,a)
        clear=lambda:ev("()=>lateShut()")
        print('── 처치: 설정 시각')
        r=await ev(DO,['세포탁심 IV 0.9mL',10,None]);ck('제때(10분 뒤) 누르면 설정 시각만, 아무것도 안 물음',r['time']==r['due'] and not re.search('체크|실제',r['text']) and not r['bar'],r)
        r=await ev(DO,['세포탁심 IV 0.9mL',100,None]);ck('100분 늦으면 설정 시각 + 뒤에 (누른 시각 체크) · 처치한 사람은 그대로',r['time']==r['due'] and re.search(r'✓ 세포탁심 IV 0\.9mL '+MARK('체크')+r' · 처치: \S',r['text']) and '늦게 눌렀어요' in r['bar'],r)
        t=await ev("()=>{const p=find('care','h1');return [careChart(p,careRows(p,'today','all'),'all'),tkChartTxt(p,tkToday(p))]}")
        ck('차트 복사 글과 처치 창 복사 글에도 같이',all(re.search(MARK('체크'),x) for x in t),t)
        await pg.click('#lateM [data-lt=due]');await pg.wait_for_timeout(900);r2=await ev(GET)
        ck('제시간에 했어요 → 표시가 없어지고 처치 기록 시각도 설정 시각 (누른 시각은 따로 남음)',not re.search('체크',r2['text']) and r2['ht']==r['due'] and r2['hp'] and not r2['bar'],r2)
        vals=lambda x:list(x.values()) if isinstance(x,dict) else (x or [])
        lid=await ev("()=>LAST.lid")
        for _ in range(30):   # 컴퓨터가 바쁘면 저장이 조금 늦게 도착함
            d=DB['rooms']['songpa-baro-care']['care_patients']['h1'];srv=[l for l in vals(d.get('logs')) if l and l['id']==lid]
            if srv and '체크' not in srv[0]['text']: break
            await pg.wait_for_timeout(200)
        ck('서버에도 고친 글로 남음',len(srv)==1 and '체크' not in srv[0]['text'],srv)
        r=await ev(DO,['세포탁심 IV 0.9mL',40,None]);ck('일반 처치는 40분 늦어도 표시 없음',not re.search('체크',r['text']) and not r['bar'],r)
        r=await ev(DO,['인슐린 SC 2U',40,None]);ck('인슐린은 30분 넘으면 표시',re.search(MARK('체크'),r['text']) and r['bar'],r)
        await pg.click('#lateM [data-lt=now]');r2=await ev(GET);ck('방금 했어요 → 체크 표시 그대로, 줄은 닫힘',re.search(MARK('체크'),r2['text']) and not r2['bar'],r2)
        r=await ev(DO,['세포탁심 IV 0.9mL',-90,None]);ck('90분 일찍 눌러도 표시 (안 물음)',re.search(MARK('체크'),r['text']) and r['time']==r['due'] and not r['bar'],r)
        print('── 실제 시각 고르기')
        r=await ev(DO,['세포탁심 IV 0.9mL',180,None]);pick=await ev("()=>hhmm(Date.now()-90*6e4)");await pg.fill('#ltTm',pick);await pg.click('#lateM [data-lt=pick]');await pg.wait_for_timeout(300);r2=await ev(GET)
        ck('고른 시각이 설정과 1시간 넘게 다르면 (시각 실제)',r2['time']==r['due'] and re.search(MARK('실제'),r2['text']) and pick in r2['text'] and r2['ht']==pick,[pick,r2])
        r=await ev(DO,['세포탁심 IV 0.9mL',180,None]);pick=await ev("()=>hhmm(Date.now()-170*6e4)");await pg.fill('#ltTm',pick);await pg.click('#lateM [data-lt=pick]');await pg.wait_for_timeout(300);r2=await ev(GET)
        ck('고른 시각이 설정과 가까우면 표시 없음',not re.search('체크|실제',r2['text']) and r2['ht']==pick,[pick,r2])
        r=await ev(DO,['드레싱',200,{'skip':1}]);ck('안 함(생략)은 표시·질문 없음',r['text'].startswith('✕ ') and not re.search('체크',r['text']) and not r['bar'],r)
        print('── 바이탈: 잰 시각')
        await clear();r=await ev(DO,['체온 측정',100,{'v':{'t':38.6}}]);ck('처치표에서 완료한 바이탈은 잰(누른) 시각 · 표시 없음',r['time']==r['now'] and not re.search('체크',r['text']) and r['bar'],r)
        t=await ev("()=>{const p=find('care','h1');return careChart(p,careRows(p,'today','nurse'),'nurse',true)}");ck('바이탈 표에도 잰 시각',f"{r['now']} \t38.6" in t,t)
        await pg.click('#lateM [data-lt=due]');await pg.wait_for_timeout(300);r2=await ev(GET);ck('제시간에 쟀으면 설정 시각으로 옮김',r2['time']==r['due'] and r2['ht']==r['due'],r2)
        r=await ev("""()=>{const p=find('care','h1');p.logs=[];p.tasks=[];const D=new Date();D.setHours(8,0,0,0);const put=(m,n,v)=>{const t={id:n+m,name:n,due:+D,every:4,h:[]};p.tasks.push(t);const at=+D+m*6e4,lid='l'+at+n;t.h.push({lid,due:+D,t:at,by:'박간호',v});p.logs.unshift({id:lid,time:hhmm(at),d:dStr(new Date(at)),at,text:`✓ ${n} · ${vTxt(v)} · 처치: 박간호`})};
          put(12,'심박수 측정',{hr:120});put(13,'호흡수 측정',{rr:24});put(16,'체온 측정',{t:38.5});put(30,'혈압 측정',{bp:130});const c=careChart(p,careRows(p,'all','nurse'),'nurse',true);return [c,vitMg(vitRows(p)).map(r=>[hhmm(r.due),Object.keys(r.v).join()])]}""")
        ck('5분 안에 잰 항목은 한 줄, 더 떨어지면 따로 (복사 표)','08:12 \t120 \t24 \t38.5 \t- ' in r[0] and '08:30 \t- \t- \t- \t130' in r[0],r[0])
        ck('📊 표 그림도 같은 모양',r[1]==[['08:12','hr,rr,t'],['08:30','bp']],r[1])
        print('── 급여: 처치표의 식이에 맞으면 설정 시각')
        FE="""(ago)=>{const p=find('care','h1');p.logs=[];p.feed=[];p.tasks=[{id:'meal',name:'식이 급여',due:Date.now()-ago*6e4,every:12,h:[]}];const due=p.tasks[0].due;feOpen(p.id);feUsual('a/d',{});const l=p.logs.find(x=>/^🍽 a\\/d/.test(x.text));return {time:l.time,due:hhmm(due),text:l.text,bar:!!document.getElementById('lateM')}}"""
        await clear();r=await ev(FE,30);ck('30분 뒤에 급여를 적으면 설정 시각',r['time']==r['due'] and not re.search(MARK('줌'),r['text']) and not r['bar'],r)
        r=await ev(FE,100);ck('100분 뒤면 설정 시각 + (준 시각 줌)',r['time']==r['due'] and re.search(MARK('줌'),r['text']) and not r['bar'],r)
        await b.close()
    print('errors',errs)
asyncio.run(main())
