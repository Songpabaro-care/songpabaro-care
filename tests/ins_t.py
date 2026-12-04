import re,asyncio,json,time
exec(open('tests/vet_t.py',encoding='utf-8').read().split('async def run(')[0])
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"원장님 폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':844})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        for sp,bg in [("dog",0),("dog",300),("dog",180),("cat",120),("dog",90)]:
            r=await pg.evaluate(f"(()=>{{S.cw=Object.assign(S.cw||{{}},{{bw:'10',sp:'{sp}'}});S.cv=Object.assign(S.cv||{{}},{{in_bg:'{bg or ''}'}});const c=CALCS.find(c=>c.k==='ins');return c.res()}})()")
            print('==',sp,bg);print('\n'.join(r[1:2]+r[-12:-6] if '{sp}'=='x' else r[1:2]) if isinstance(r,list) else r)
        print('그룹',await pg.evaluate("CGRP.find(g=>g[1].includes('ins'))[0]"))
        await pg.evaluate("S.ck='ins'");
        print('errors',errs);await b.close()
asyncio.run(main())

async def shot():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        pg=await (await b.new_context(viewport={'width':390,'height':1500})).new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.route(re.compile(r'^https?://'),handle)
        await pg.goto('file:///home/claude/repo/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        await pg.evaluate("S.room='calc';S.cw=Object.assign(S.cw||{},{bw:'10',sp:'dog'});S.ck='ins';render()");await pg.wait_for_timeout(400)
        await pg.fill('[data-cin=in_bg]','300') if await pg.locator('[data-cin=in_bg]').count() else None
        await pg.wait_for_timeout(400);await pg.screenshot(path='/home/claude/ins.png',full_page=True);print('errors',errs);await b.close()
asyncio.run(shot())
