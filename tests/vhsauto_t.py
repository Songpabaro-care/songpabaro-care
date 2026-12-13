# 🪜 척추 칸 자동 눈금(시험) + 돋보기/단축키/차트용 문장 (vhs.html) — 줄무늬 가짜 영상으로 확인
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':900},permissions=['clipboard-read','clipboard-write'])
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL)
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=400;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,800,400);x.fillStyle='#ccd';for(let i=0;i<20;i++)x.fillRect(60+i*30,180,26,40);return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhs_stripes.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_stripes.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await c(60,200);await c(600,200);await c(60,260);await c(210,260);await c(120,320);await c(120,360)   # 긴 축 150px = 5칸
        await pg.mouse.move(box['x']+300*z,box['y']+300*z);await pg.wait_for_timeout(100)
        if await pg.evaluate('getComputedStyle(document.getElementById("lp")).display')!='block':bad.append('돋보기 안 보임')
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        v=float(await pg.input_value('#nA') or 0)
        print('자동 칸 수',v)
        if abs(v-5.0)>0.4:bad.append('자동 눈금 오차 큼 %s'%v)
        await pg.keyboard.press('l')
        await pg.wait_for_timeout(100)
        await pg.fill('#nA','5');await pg.fill('#nB','4.5');await pg.wait_for_timeout(200)
        t=await pg.inner_text('#sen');print(t)
        if 'VHS 9.5' not in t:bad.append('문장 이상 '+t)
        await pg.click('#bSen');await pg.wait_for_timeout(200)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
