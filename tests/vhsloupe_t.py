# 돋보기는 기본 1.7배(K 키로 보통·크게·아주 크게), VLAS 단계에서는 더 크고(주변이 더 넓게 보임) 다른 단계는 그대로인지 (vhs.html)
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        png=await pg.evaluate("()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#778';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}")
        open('/tmp/vhs_lp.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_lp.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        box=await pg.locator('#cv').bounding_box()
        sz='()=>{const l=document.getElementById("lp");return[l.width,getComputedStyle(l).display,Math.round(l.getBoundingClientRect().width)]}'
        await pg.mouse.move(box['x']+300,box['y']+300);await pg.wait_for_timeout(100);a=await pg.evaluate(sz)
        await pg.keyboard.press('4');await pg.mouse.move(box['x']+320,box['y']+300);await pg.wait_for_timeout(100);v=await pg.evaluate(sz)
        await pg.keyboard.press('2');await pg.mouse.move(box['x']+340,box['y']+300);await pg.wait_for_timeout(100);a2=await pg.evaluate(sz)
        print('일반/VLAS/다시 일반',a,v,a2)
        await pg.keyboard.press('k');await pg.mouse.move(box['x']+300,box['y']+300);await pg.wait_for_timeout(100);ab=await pg.evaluate(sz)
        if ab[0]!=360:bad.append('K 키로 아주 크게가 안 됨 %s'%ab)
        await pg.keyboard.press('k');await pg.mouse.move(box['x']+310,box['y']+300);await pg.wait_for_timeout(100);ac=await pg.evaluate(sz)
        if ac[0]!=150:bad.append('K 키 보통이 안 됨 %s'%ac)
        if a[0]!=255 or a[1]!='block':bad.append('일반 돋보기 이상 %s'%a)
        if v[0]!=391 or v[2]<385:bad.append('VLAS 돋보기가 안 커짐 %s'%v)
        if a2[0]!=255:bad.append('다른 단계로 가도 큰 채로 %s'%a2)
    print('bad',bad,'errors',errs)
asyncio.run(main())
