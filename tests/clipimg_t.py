# 보호자 그림 📋 복사: CCECAI·치아 그림이 클립보드에 PNG로 들어감 (인투벳 차트에 Ctrl+V) · 저장 버튼은 그대로 파일
import asyncio,re,sys,base64
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
async def main():
    bad=[]
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"checkup_patients":{"c1":{"id":"c1","name":"초코","chartNo":"1","species":"dog","sex":"M","pe":{"cca":"1","ccp":"2","ccv":"0","tfx":"104","miss":"306"}}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1000},permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(1200)
        for cat,act,fn in [('CCECAI','ccpngc','cc'),('Dent','dentpngc','dent')]:
            await pg.evaluate(f"S.sel.checkup='c1';S.oCat='{cat}';render()");await pg.wait_for_timeout(400)
            await pg.evaluate("navigator.clipboard.writeText('x')")
            await pg.click(f'[data-act="{act}"]');await pg.wait_for_timeout(1500)
            r=await pg.evaluate("""(async()=>{const it=await navigator.clipboard.read();const t=it[0].types;const b=await it[0].getType('image/png');const fr=new FileReader();const d=await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(b)});return [t,b.size,d]})()""")
            print(cat,r[0],r[1],await pg.evaluate("(document.querySelector('.toast')||{}).textContent||document.body.innerText.match(/📋 그림[^\\n]*/)?.[0]"))
            bad.append(cat) if not(r[0]==['image/png'] and r[1]>20000) else None
        async with pg.expect_download() as d: await pg.click('[data-act="dentpng"]')
        fn=(await d.value).suggested_filename;print('download',fn)
        if fn!='dental.png': bad.append('download')
        print('errs',errs);print('ALL OK' if not bad and not errs else 'FAIL '+str(bad))
asyncio.run(main())
