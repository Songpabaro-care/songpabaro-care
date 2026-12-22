# 처치표 만들기 = 시간표 한 화면: 약 줄 → ＋ 줄 하나 → ⚡수시 처치 경계줄 → 관찰 줄 → ＋ 줄 하나, 팝업으로 약·관찰·수시 처치 넣기
import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
async def main():
    now=int(time.time()*1000)
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"테스트견","species":"dog","category":"입원","bw":"3.2","logs":[],"tasks":[
      {"id":"t1","name":"세파졸린 IV 0.3mL (22mg/kg BID)","every":12,"due":now+3600000,"c":now-3600000},
      {"id":"t2","name":"체온 측정","every":4,"due":now+1800000,"c":now-3600000},{"id":"t3","name":"귀 세정","every":24,"due":now+1800000,"c":now-3600000}]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/opt/pw-browsers/chromium');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':900})
        pg=await ctx.new_page();pg.set_default_timeout(6000);pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        pg.on('dialog',lambda d:asyncio.ensure_future(d.accept()))
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='plan';tkRender()}");await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>({cols:document.querySelectorAll('.sht thead th').length,rows:[...document.querySelectorAll('.sht tbody tr')].map(t=>t.className+':'+t.querySelector('.shl b').textContent)})");print(json.dumps(r,ensure_ascii=False))
        if r['cols']!=19:errs.append('18시간 칸이 아님 %s'%r['cols'])
        k=[x.split(':')[0].split(' ')[0] for x in r['rows']]
        if k!=['','','shadd','shbd','shbd','','shadd']:errs.append('줄 순서 이상 %s'%k)
        # 팝업은 실제 클릭과 실제로 보이는지로 확인 (open 글자만 보면 .ioc 충돌처럼 화면에 남아 있는 걸 놓침)
        async def vis(sel):return await pg.locator(sel).count()>0 and await pg.locator(sel).first.is_visible()
        async def ck(n,ok,x=''):
            print('PASS' if ok else 'FAIL',n,x)
            if not ok:errs.append(n)
        T="find('care','h1').tasks"
        plus='tr.shadd [data-k=drug].shp >> nth=2'
        for nm,cl in (('닫기 버튼',lambda:pg.click('#dpM [data-act=shclose]')),('바깥 누르기',lambda:pg.mouse.click(4,4))):
            await pg.click(plus);await pg.wait_for_timeout(200);o=await vis('#dpM');await cl();await pg.wait_for_timeout(200)
            await ck('약 팝업 '+nm+'로 닫힘',o and not await vis('#dpM'))
        await pg.click('tr.shadd [data-k=obs].shp >> nth=2');o=await vis('#obM');await pg.click('#obM [data-act=shclose]');await ck('관찰 팝업 닫힘',o and not await vis('#obM'))
        await pg.click('tr.shbd [data-k=tx] >> nth=2');o=await vis('#shM');await pg.click('#shM [data-act=shclose]');await ck('수시 처치 팝업 닫힘',o and not await vis('#shM'))
        await pg.click('td.shn >> nth=0');o=await vis('#shR');await pg.click('#shR [data-act=shclose]');await ck('줄 이름 팝업 닫힘',o and not await vis('#shR'))
        # 용량 조절: 파모티딘 0.5mg/kg
        async def pick(n):await pg.locator('#dpM .dpc',has_text=n).first.click();await pg.wait_for_timeout(150)
        ml=lambda:pg.inner_text('#dpMl')
        await pg.click(plus);await pick('파모티딘');await pg.fill('#dpD','0.5');await pg.fill('#dpC','2');m0=await ml()
        await pg.click('[data-act=dpstep][data-v="1"]');m1=await ml();d1=await pg.input_value('#dpD');await pg.click('[data-act=dpstep][data-v="-1"]');m2=await ml()
        await ck('용량 ＋/− 로 mL 바로 바뀜',m0==m2=='0.8mL' and m1=='0.96mL' and d1=='0.6',(m0,m1,m2,d1))
        await pg.fill('#dpC','4');await ck('농도 바꾸면 mL 바뀜',await ml()=='0.4mL',await ml());await pg.fill('#dpC','2')
        await pg.fill('#dpD','50');await ck('참고 범위 밖이면 경고',await pg.locator('#dpRg .rgbox.out').count()==1)
        await pg.fill('#dpD','');n0=await pg.evaluate(T+'.length');await pg.click('[data-act=dpgo]');await ck('용량이 비면 안 들어감',await vis('#dpM') and await pg.evaluate(T+'.length')==n0)
        await pg.fill('#dpD','0.7');await pg.click('#dpM [data-act=dpfq][data-v=SID]');await ck('간격을 바꿔도 용량 유지',await pg.input_value('#dpD')=='0.7')
        await pg.screenshot(path='/tmp/sh_drug.png')
        await pg.evaluate("()=>{cartOf(find('care','h1')).push({key:'t:산책',kind:'t',name:'산책',every:8,at:0})}")
        await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(400)
        if await vis('#rsM'):await pg.fill('#rsWhy','시험');await pg.click('[data-act=rsok]');await pg.wait_for_timeout(400)
        t=await pg.evaluate("()=>{const t="+T+".slice(-1)[0];return [t.name,t.every,t.rx.d,!!t.sh,S.tkTab,cartOf(find('care','h1')).map(x=>x.name)]}")
        await ck('고친 용량으로 한 줄만 들어가고 바구니는 그대로','파모티딘 IV 1.12mL (0.7mg/kg SID' in t[0] and t[1:]==[24,0.7,False,'plan',['산책']] and not await vis('#dpM'),t)
        await pg.evaluate("()=>{S.cart.h1=[]}")
        # 약 안전 확인에서 돌아가면 팝업이 고친 값 그대로 다시 열리고, 다음 약이 수시로 잘못 들어가지 않음
        await pg.evaluate("()=>{window._rs=rxSafety;rxSafety=()=>[{lv:1,m:'시험',d:'시험'}]}")
        n0=await pg.evaluate(T+'.length')
        await pg.click('tr.shinj td.nw');await pick('파모티딘');await pg.fill('#dpD','0.9');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(200)
        s1=await vis('#rsM');await pg.click('[data-act=rsback]');await pg.wait_for_timeout(200)
        await ck('돌아가서 고치기 → 팝업에 값 유지',s1 and await vis('#dpM') and await pg.input_value('#dpD')=='0.9' and await pg.evaluate(T+'.length')==n0)
        await pg.click('#dpM [data-act=shclose]');await pg.evaluate("()=>{rxSafety=()=>[]}")
        await pg.click(plus);await pick('파모티딘');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(300)
        await ck('취소한 수시가 다음 약에 안 섞임',await pg.evaluate("()=>{const t="+T+".slice(-1)[0];return !t.sh&&t.every>0}"))
        # 수시 주사 → 바로 기록, 그 칸에서 다시 빼기
        await pg.click('tr.shinj td.nw');await pick('파모티딘');await pg.click('[data-act=dpgo]');await pg.wait_for_timeout(400)
        t=await pg.evaluate("()=>{const t="+T+".filter(x=>x.sh&&isDrug(x));return t.map(x=>[(x.h||[]).length,x.every])}");await ck('수시 주사 바로 기록',t==[[1,0]],t)
        await pg.click('tr.shinj td.nw');await pg.click('#dpM [data-act=shdel]');await pg.wait_for_timeout(300)
        await ck('수시 주사 빼기',await pg.evaluate("()=>"+T+".filter(x=>x.sh).length")==0);await pg.click('#dpM [data-act=shclose]')
        await pg.evaluate("()=>{rxSafety=window._rs}")
        # 관찰 · 수시 처치 · 칸 눌러 완료
        n0=await pg.evaluate(T+'.length');await pg.click('tr.shadd [data-k=obs].shp >> nth=3');await pg.click('[data-act=obpick][data-v="혈당 측정"]');await pg.click('[data-act=obgo]');await pg.wait_for_timeout(300)
        await ck('관찰 한 줄 들어감',await pg.evaluate(T+'.length')==n0+1 and not await vis('#obM'))
        await pg.click('tr.shbd [data-k=tx].nw');await pg.click('#shM .shchip[data-n="체온 측정"]');await pg.wait_for_timeout(300)
        await ck('수시 처치 바로 기록',await pg.evaluate("()=>"+T+".filter(x=>x.sh&&(x.h||[]).length===1).length")==1 and not await vis('#shM'))
        await pg.click('.sht td.on[data-t=t3]:not(.dn)');await pg.wait_for_timeout(300)
        await ck('칸 눌러 완료',await pg.evaluate("()=>"+T+".find(x=>x.id==='t3').n")==1)
        # 지난 처치 빨강 · 시간 눌러 한 번에 완료 · 수액 · 복사
        await pg.evaluate("()=>{const p=find('care','h1'),n=Date.now(),h=new Date();h.setMinutes(0,0,0);const due=h.getTime()-36e5;p.tasks.push({id:'lt1',name:'지난 처치 A',every:0,due,c:due,h:[]},{id:'lt2',name:'지난 처치 B',every:0,due,c:due,h:[]},{id:'fx1',name:'💧 수액 확인 · 시험',every:4,due:n+36e5,c:n,h:[],fl:{bag:500,left:500,mlh:20,st:n}});tkRender()}");await pg.wait_for_timeout(300)
        await ck('지난 처치 빨간색',await pg.locator('.sht td.on.late[data-t=lt1]').count()==1)
        a=await pg.get_attribute('.sht td.on.late[data-t=lt1]','data-x');h=await pg.evaluate("x=>{const d=new Date(+x);d.setMinutes(0,0,0);return d.getTime()}",a)
        await pg.click('.sht th[data-a="%d"]'%h);o=await vis('#shH');await pg.click('#shH [data-act=shhrgo]');await pg.wait_for_timeout(400)
        await ck('시간 눌러 한 번에 완료',o and not await vis('#shH') and await pg.evaluate("()=>"+T+".filter(x=>/^lt/.test(x.id)&&(x.h||[]).length===1).length")==2)
        await ck('끝낸 줄 이름은 빨갛지 않음',await pg.locator('.sht td.shl.late').count()==0)
        await pg.click('tr.shbd [data-k=tx].nw');await ck('수시 처치 팝업에 수액',await pg.locator('#shM [data-act=fxbag]').count()==1 and await pg.locator('#shM [data-act=fxfix]').count()==1);await pg.click('#shM [data-act=shclose]')
        await ck('표 아래 복사 버튼',await vis('.shw [data-act=tkcopy][data-v=new]'))
        await ck('18칸',await pg.locator('.sht thead th[data-a]').count()==18)
        sl=await pg.evaluate("()=>{const g=document.querySelector('.shg');g.scrollLeft=9999;const v=g.scrollLeft;tkRender();return [v,document.querySelector('.shg').scrollLeft]}")
        await ck('옆으로 밀 수 있고 다시 그려도 유지',sl[0]>50 and abs(sl[0]-sl[1])<2)
        await pg.click('[data-act=shnav][data-v="0"]');await ck('지금 누르면 처음으로',await pg.evaluate("document.querySelector('.shg').scrollLeft")==0)
        await pg.screenshot(path='/tmp/sh_table.png')
        # 폰: 닫기가 화면 안에 있고 눌림
        await pg.set_viewport_size({'width':390,'height':780});await pg.wait_for_timeout(400)
        await pg.evaluate("()=>{tkOpen('h1');S.tkTab='plan';tkRender()}");await pg.wait_for_timeout(300)
        await pg.click('tr.shadd [data-k=drug].shp >> nth=1');await pick('파모티딘');await pg.screenshot(path='/tmp/sh_phone.png')
        await pg.evaluate("()=>document.documentElement.dataset.theme='dark'");await pg.wait_for_timeout(200);await pg.screenshot(path='/tmp/sh_dark.png')
        await pg.click('#dpM [data-act=shclose]');await ck('폰에서 닫힘',not await vis('#dpM'));await pg.screenshot(path='/tmp/sh_dark2.png')
        await b.close();print('errors',errs)
asyncio.run(main())
