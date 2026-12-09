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
      "__img":1,"checkup_patients":{"c1":{"id":"c1","name":"나나","species":"cat","chartNo":"7995","soap":{"s":"","o":"","a":"","p":""},"pe":{}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await b.new_page(viewport={'width':1300,'height':900});pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/songpabaro-care/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("()=>setRoom('checkup')");await pg.wait_for_timeout(1500)
        await pg.evaluate("()=>{S.sel.checkup='c1';S.oCat='Urinalysis';render()}");await pg.wait_for_timeout(1200)
        info=await pg.evaluate("()=>[!!document.querySelector('.uain'),!!document.querySelector('.uain .uaimg img'),(document.querySelector('.uain')||{}).innerText]");print(info, await pg.evaluate('()=>(S.p.checkup||[]).length'))
        if not info[0] or not info[1]: errs.append('inline')
        if info[0]: await pg.evaluate("()=>document.querySelector('[data-act=uafilli]').dispatchEvent(new MouseEvent('click',{bubbles:true}))");await pg.wait_for_timeout(300)
        pe=await pg.evaluate("()=>S.p.checkup[0].pe");print(pe)
        if not pe or pe.get('sg')!='1.046': errs.append('fill')
        el=await pg.query_selector('.uain')
        if el: await el.screenshot(path='/tmp/uain.png')
        await b.close();print('errors',errs)
asyncio.run(main())
