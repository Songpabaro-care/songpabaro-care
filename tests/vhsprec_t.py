# 정밀 방식에서도 L'·S'·V' 겹침 선이 그려지는지 (vhs.html)
import asyncio,glob,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        open('/tmp/vhs_prec.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=600;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,600);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/vhs_prec.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await pg.click('#bModeP')
        for i in range(8):await c(60,50+40*i)
        await pg.keyboard.press('Enter')
        await c(200,100);await c(200,300)      # 긴 축 200px
        await c(120,200);await c(280,200)      # 짧은 축
        await pg.wait_for_timeout(200)
        red=await pg.evaluate("""(z)=>{const c=document.getElementById('cv'),W=c.width,H=c.height,d=c.getContext('2d').getImageData(0,0,W,H).data;let n=0;const x1=Math.floor(110*z);for(let y=0;y<H;y++)for(let xx=0;xx<x1;xx++){const i=(y*W+xx)*4;if(d[i]>230&&d[i+1]<110&&d[i+2]<110)n++}return n}""",z)
        print('정밀 방식 T4 쪽 빨간 겹침 선 픽셀',red)
        if red<100:bad.append('정밀 방식에서 L\' 겹침 선이 안 그려짐 %s'%red)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
