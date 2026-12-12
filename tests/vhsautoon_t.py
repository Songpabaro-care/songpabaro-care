# T4 점 2개만 찍으면 눈금이 바로 켜지고, 장축·단축 점을 찍으면 척추 수가 자동으로 채워지는지 (vhs.html)
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=400;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,800,400);x.fillStyle='#ccd';for(let i=0;i<20;i++)x.fillRect(60+i*30,180,26,40);return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhs_stripes2.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_stripes2.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await c(60,200)
        a0=await pg.evaluate('__vhs.at');await c(600,200);a1=await pg.evaluate('__vhs.at')
        print('눈금 수 T4 1점/2점',a0,a1)
        if not(a0==0 and a1>=10):bad.append('T4 두 점 뒤 눈금이 안 켜짐 %s %s'%(a0,a1))
        tm=await pg.evaluate('__vhs.ticksMeta()');print('저장용 눈금',tm and (len(tm['pts']),tm['fixed']))
        if not tm or len(tm['pts'])<10 or tm['fixed'] or abs(tm['pts'][0][0]-60)>3:bad.append('저장용 눈금 이상 %s'%tm)
        await c(60,260);await c(210,260)           # 장축 150px = 5칸
        na=float(await pg.input_value('#nA') or 0);print('장축 칸 수',na)
        if abs(na-5)>0.4:bad.append('장축 칸 수 자동 입력 이상 %s'%na)
        await c(120,320);await c(120,356)           # 단축
        nb=float(await pg.input_value('#nB') or 0);print('단축 칸 수',nb)
        if nb<=0:bad.append('단축 칸 수 자동 입력 안 됨')
        # 직접 고친 값은 이후에 덮어쓰지 않음
        await pg.fill('#nA','6.5');await pg.evaluate('document.activeElement.blur()')
        await pg.keyboard.press('2');await pg.keyboard.press('ArrowRight');await pg.wait_for_timeout(100)
        na2=await pg.input_value('#nA');print('직접 고친 값 유지',na2)
        if na2!='6.5':bad.append('직접 고친 값을 덮어씀 %s'%na2)
    print('bad',bad,'errors',errs)
asyncio.run(main())
