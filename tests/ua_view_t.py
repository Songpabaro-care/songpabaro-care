import asyncio,re,json,time
src=open('/home/claude/songpabaro-care/tests/lis_t.py',encoding='utf-8').read()
exec(src[:src.index('async def main():')])
from playwright.async_api import async_playwright
async def main():
    t=int(time.time()*1000)
    it={"USG":"1.0460","U-RBC":"30 /µL","U-WBC":"3 /µL","U-SEC":"0-5 /µL","U-nSEC":"5-25 /µL","U-CaOx":"0-5 /µL","U-STR":"0-5 /µL","U-결정기타":"0-5 /µL","U-HYC":"0-1 /µL","U-nHYC":"0-1 /µL","U-세균":"Negative"}
    IMG="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    DB['uaimg']={'songpa-baro-care':{'7995':{'20261206133615':{'d':IMG,'t':t}}}}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"1진료실 PC","ok":True}},"rooms":{"songpa-baro-care":{"config":{"lab":{"mode":"use"}},
      "labv":{"7995":{"URINE":{"t":t-60000,"u":"fluidlab #000189 · 2026-12-06 13:36:15","items":it}}},
      "__img":1,"care_patients":{"h1":{"id":"h1","name":"나나","species":"cat","category":"입원","chartNo":"7995","logs":[]}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await b.new_page(viewport={'width':1300,'height':900});pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>{S.room='care';S.sel.care='h1';render()}");await pg.wait_for_timeout(400)
        C=lambda q:pg.evaluate(f"()=>document.querySelector('{q}').dispatchEvent(new MouseEvent('click',{{bubbles:true}}))")
        n=await pg.evaluate("()=>document.querySelectorAll('[data-act=uaopen]').length");print('btn',n)
        if not n: errs.append('no btn'); print(await pg.evaluate("()=>[ST.labv&&Object.keys(ST.labv.v||{}),labMode()]"))
        else:
            await C('[data-act=uaopen]');await pg.wait_for_timeout(300)
            await C('[data-act=uaset][data-k=src][data-v=cystocentesis]');await pg.wait_for_timeout(300)
            await C('[data-act=uaset][data-k=cla][data-v=clear]');await pg.wait_for_timeout(300)
            await pg.wait_for_timeout(600);im=await pg.evaluate("()=>!!document.querySelector('#uaImg img')");print('img',im)
            if not im: errs.append('img')
            txt=await pg.evaluate("()=>document.querySelector('#uaS .pre').textContent");print(txt)
            ua=await pg.evaluate("()=>S.p.care[0].ua");print(ua)
            if 'Source: cystocentesis' not in txt or 'RBC 30 /µL ↑' not in txt: errs.append('text')
            bb=await pg.evaluate("()=>{const r=document.querySelector('#uaS').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}}")
            await pg.screenshot(path='/tmp/ua.png',clip=bb)
        await b.close();print('errors',errs)
asyncio.run(main())
