import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
rows=[("검사-일역(털구)<BC","1"),("검사-털 역 (털 Z)-Chemistry(@*E\\)","5"),("검사-일역(털청)-털액가스","1"),("검사-일역-주!장염(cP니,fPLl)","1"),("검사-털압주정","1"),("내복약-1일(~5kg)","28"),("진찰비(~10kg)","1"),("처치-레이저(~10kg)","1")]
J={"v":1,"t":0,"qx":500,"pet":"푸스","nums":["8985","6884"],"prev":"이전 클립보드","rows":[{"y":40+i*20,"c":[{"x":120,"t":n},{"x":330,"t":"회"},{"x":500,"t":q},{"x":600,"t":"0"},{"x":900,"t":"29,700 문석준"}]} for i,(n,q) in enumerate(rows)]}
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"푸스","species":"cat","category":"외래","chartNo":"8985","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1300,'height':900});await ctx.grant_permissions(['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2200)
        await pg.evaluate("()=>{qls('planbtn','1');fcPlanBtn()}")
        J['t']=int(time.time()*1000)
        await pg.evaluate("j=>{S.planWait=Date.now();planHandle('SBPLAN:'+JSON.stringify(j))}",J);await pg.wait_for_timeout(500)
        r=await pg.evaluate("()=>({sel:[...Q.sel],n:Q.chemN,pre:Q.pre&&Q.pre.name,cnt:document.querySelector('.qcnt')&&document.querySelector('.qcnt').textContent,btn:!!document.querySelector('[data-act=plango]')})");print(json.dumps(r,ensure_ascii=False))
        if r['n']!=5 or set(r['sel'])!={'CBC','혈액가스','췌장염 키트','혈압','레이저'} or r['pre']!='푸스':errs.append('parse')
        await pg.evaluate("()=>{const C=document.querySelector('[data-act=qpanel][data-v=\"간 4종\"]');C.click()}");await pg.wait_for_timeout(200)
        print(await pg.evaluate("()=>document.querySelector('.qcnt').textContent"))
        el=await pg.query_selector('#qom .sheet') or await pg.query_selector('#qom')
        bb=await pg.evaluate("()=>{const r=(document.querySelector('#qom .sheet')||document.querySelector('#qom')).getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:Math.min(r.height,880)}}")
        await pg.screenshot(path='/tmp/plan.png',clip=bb)
        await b.close();print('errors',errs)
asyncio.run(main())
