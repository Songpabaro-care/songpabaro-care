# 폰(터치): 누르는 동안 돋보기가 뜨고, 손가락을 뗄 때 점이 찍히는지 (vhs.html)
import asyncio,glob,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':420,'height':800},has_touch=True,is_mobile=True)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        open('/tmp/vhs_t.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/vhs_t.png');await pg.wait_for_timeout(400)
        cdp=await ctx.new_cdp_session(pg)
        async def touch(t,x,y):await cdp.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[] if t=='touchEnd' else [{'x':x,'y':y}]})
        box=await pg.locator('#cv').bounding_box()
        # 영역 지정(자르기)도 손가락으로
        x0,y0=box['x']+5,box['y']+5;x1,y1=box['x']+box['width']-5,box['y']+box['height']-5
        await touch('touchStart',x0,y0);await touch('touchMove',(x0+x1)/2,(y0+y1)/2);await touch('touchMove',x1,y1);await touch('touchEnd',0,0);await pg.wait_for_timeout(300)
        print('mode',await pg.evaluate('__vhs.mode'))
        box=await pg.locator('#cv').bounding_box()
        cx,cy=box['x']+80,box['y']+80
        await touch('touchStart',cx,cy);await pg.wait_for_timeout(100)
        shown=await pg.evaluate('getComputedStyle(document.getElementById("lp")).display')
        n0=await pg.evaluate('__vhs.P.t4.length')
        await touch('touchMove',cx+30,cy+10);await pg.wait_for_timeout(100)
        await touch('touchEnd',0,0);await pg.wait_for_timeout(200)
        t4=await pg.evaluate('__vhs.P.t4');z=await pg.evaluate('__vhs.z')
        print('눌렀을 때 돋보기',shown,'· 누른 동안 점 수',n0,'· 뗀 뒤',t4)
        if shown!='block':bad.append('누르는 동안 돋보기 안 보임')
        if n0!=0:bad.append('누르자마자 점이 찍힘(손 뗄 때 찍혀야 함)')
        if len(t4)!=1:bad.append('손 뗀 뒤 점 없음')
        else:
            ex_=(cx+30-box['x'])/z;ey_=(cy+10-box['y'])/z
            if abs(t4[0][0]-ex_)>3 or abs(t4[0][1]-ey_)>3:bad.append('점이 손 뗀 위치가 아님')
        if await pg.evaluate('getComputedStyle(document.getElementById("lp")).display')!='none':bad.append('손 뗀 뒤 돋보기가 안 사라짐')
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
