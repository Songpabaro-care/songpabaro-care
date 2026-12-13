# 🪜 척추 경계 기준(6단계): 경계 2개를 찍으면 그 간격으로 눈금을 이어 가는지 (vhs.html)
import asyncio,glob,os,base64,re
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        # 한 칸 30px, 틈이 깊은 칸/얕은 칸이 번갈아 나오는 줄무늬 (자동은 60px로 착각하기 쉬움)
        js="""()=>{const c=document.createElement('canvas');c.width=900;c.height=400;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,900,400);
        for(let i=0;i<26;i++){x.fillStyle=i%2?'#e0e0f0':'#9090a8';x.fillRect(60+i*30,180,i%2?27:22,40)}return c.toDataURL('image/png').split(',')[1]}"""
        open('/tmp/vhs_seed.png','wb').write(base64.b64decode(await pg.evaluate(js)))
        async def setup():
            await pg.goto(URL);await pg.set_input_files('#file','/tmp/vhs_seed.png');await pg.wait_for_timeout(400)
            box=await pg.locator('#cv').bounding_box()
            await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
            z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
            return z,box
        z,box=await setup()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await c(60,200);await c(150,200);await c(60,260);await c(210,260)
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        auto=float(await pg.input_value('#nA'));m=re.search(r'약 (\d+)px',await pg.inner_text('#msg'));print('기준 없음: 간격',m.group(1),'· 칸 수',auto)
        # 6단계: 경계 3개 (T4에서 멀리)
        await pg.keyboard.press('6');await c(210,200)   # 첫 경계 1개만 찍었을 때 눈금이 확 줄어들면 안 됨
        a1=await pg.evaluate('__vhs.at');print('경계 1개 뒤 눈금 수',a1)
        if a1<6:bad.append('경계 1개만 찍었더니 눈금이 사라짐 %s'%a1)
        await c(240,200);await c(270,200)   # T4에서 멀리 떨어진 연속 경계 3개
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        seeded=float(await pg.input_value('#nA'));m=re.search(r'약 (\d+)px',await pg.inner_text('#msg'));print('경계 2개: 간격',m.group(1),'· 칸 수',seeded)
        if abs(seeded-5.0)>0.35:bad.append('경계 기준 칸 수 %s (5.0 기대)'%seeded)
        if int(m.group(1))!=30:bad.append('경계 기준 간격 %s (30 기대)'%m.group(1))
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
