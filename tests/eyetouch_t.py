# 👁 눈 그림판을 손가락(터치)으로 그릴 때: 그려지고, 그림판 위에서는 화면이 같이 스크롤되지 않고, 그림판 밖은 그대로 스크롤되는지 (태블릿 크기 + 터치 흉내)
# python3 -m http.server 8123 (index.html 있는 폴더) 후 실행
import re,asyncio
from playwright.async_api import async_playwright
bad=[]
def chk(l,c):
    print('OK ' if c else 'BAD',l)
    if not c: bad.append(l)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':820,'height':900},has_touch=True,is_mobile=True,device_scale_factor=2)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'^https://'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(1500)
        await pg.evaluate("""()=>{S.p.checkup=[{id:'e1',name:'눈이',chartNo:'31',species:'dog',category:'검진'}];S.live={checkup:true};S.cached={}}""")
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(400)
        await pg.evaluate("S.sel.checkup='e1';S.oCat='Eye';S.pqOpen=null;find('checkup','e1').pq=['Eye'];render();const g=document.getElementById('gate');if(g)g.classList.remove('open')");await pg.wait_for_timeout(600)
        await pg.evaluate("document.querySelector('.eysvg[data-s=a]').scrollIntoView({block:'center'})");await pg.wait_for_timeout(400)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=a]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        sc=await pg.evaluate("(()=>{let e=document.querySelector('.eysvg');while(e&&e!==document.documentElement){if(e.scrollHeight>e.clientHeight+5&&/auto|scroll/.test(getComputedStyle(e).overflowY))return e.className||e.id||e.tagName;e=e.parentElement}return 'window'})()")
        print('  스크롤 영역:',sc)
        get="(()=>{let e=document.querySelector('.eysvg');while(e&&e!==document.documentElement){if(e.scrollHeight>e.clientHeight+5&&/auto|scroll/.test(getComputedStyle(e).overflowY))return e.scrollTop;e=e.parentElement}return window.scrollY})()"
        s0=await pg.evaluate(get)
        cdp=await ctx.new_cdp_session(pg)
        X=lambda u:box['x']+box['w']*u/100;Y=lambda v:box['y']+box['h']*v/100
        async def tp(t,u,v):
            await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':X(u),'y':Y(v),'id':1}]})
        await tp('touchStart',60,30)
        for u,v in [(66,26),(72,28),(76,36),(74,46),(68,50),(62,44)]:
            await tp('touchMove',u,v);await pg.wait_for_timeout(30)
        await tp('touchEnd',0,0);await pg.wait_for_timeout(900)
        s1=await pg.evaluate(get)
        pe=await pg.evaluate("find('checkup','e1').pe||{}")
        print('  pe',{k:v for k,v in pe.items() if k.startswith(('eyd','ulc'))},'스크롤',s0,'→',s1)
        chk('손가락으로 그려짐(eyd_a 저장)',bool(pe.get('eyd_a')) and pe.get('ulcer_a')=='+')
        chk('그림판 위에서 손가락으로 그려도 화면이 스크롤되지 않음',abs(s1-s0)<3)
        # 그림판 밖(제목 위)에서 위로 쓸면 스크롤됨
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':60,'y':300,'id':2}]})
        for dy in range(0,260,20):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':60,'y':300+dy,'id':2}]});await pg.wait_for_timeout(25)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(700)
        s2=await pg.evaluate(get)
        chk('그림판 밖에서는 화면이 스크롤됨',abs(s2-s1)>20)
        # 각막 바깥 고리(가장자리)에서 시작해 쓸어 내리면: 점·그림이 안 생기고 화면이 스크롤됨
        await pg.evaluate("(()=>{const p=find('checkup','e1');p.pe={};render()})()");await pg.wait_for_timeout(500)
        box=await pg.evaluate("(()=>{const r=document.querySelector('.eysvg[data-s=a]').getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height}})()")
        s3=await pg.evaluate(get)
        sx,sy=box['x']+box['w']*0.5,box['y']+box['h']*0.03
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':sx,'y':sy,'id':3}]})
        for dy in range(0,200,15):
            await cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':sx,'y':sy-dy,'id':3}]});await pg.wait_for_timeout(25)
        await cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});await pg.wait_for_timeout(700)
        s4=await pg.evaluate(get);pe2=await pg.evaluate("find('checkup','e1').pe||{}")
        chk('각막 바깥에서 시작한 쓸기는 그림이 안 생김',not pe2.get('eyd_a'))
        chk('각막 바깥에서 시작한 쓸기는 화면이 스크롤됨',abs(s4-s3)>20)
        print('errors',errs,'bad',len(bad));await b.close()
asyncio.run(main())
