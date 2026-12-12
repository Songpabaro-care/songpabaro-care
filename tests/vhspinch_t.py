# 폰: 두 손가락 벌리면 확대, 같이 움직이면 사진 옮기기, 그 사이 점이 찍히지 않는지 (vhs.html)
import asyncio,glob,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':420,'height':800},has_touch=True,is_mobile=True)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        open('/tmp/vhs_pi.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=1200;c.height=800;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,1200,800);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/vhs_pi.png');await pg.wait_for_timeout(400)
        cdp=await ctx.new_cdp_session(pg)
        async def t(ty,pts):await cdp.send('Input.dispatchTouchEvent',{'type':ty,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pts)]})
        box=await pg.locator('#cv').bounding_box()
        x0,y0=box['x']+5,box['y']+5;x1,y1=box['x']+box['width']-5,box['y']+box['height']-5
        await t('touchStart',[(x0,y0)]);await t('touchMove',[((x0+x1)/2,(y0+y1)/2)]);await t('touchMove',[(x1,y1)]);await t('touchEnd',[]);await pg.wait_for_timeout(300)
        z0=await pg.evaluate('__vhs.z');await pg.evaluate('document.getElementById("stage").scrollIntoView({block:"start"})');box=await pg.locator('#stage').bounding_box();cx,cy=box['x']+box['width']/2,min(box['y']+box['height']/2,box['y']+150);print('stage',box)
        # 두 손가락 벌리기
        await t('touchStart',[(cx-30,cy),(cx+30,cy)])
        for k in range(1,7):await t('touchMove',[(cx-30-k*20,cy),(cx+30+k*20,cy)])
        await t('touchEnd',[]);await pg.wait_for_timeout(300)
        z1=await pg.evaluate('__vhs.z');pts=await pg.evaluate('__vhs.P.t4.length');print('배율',round(z0,2),'→',round(z1,2),'· 그 사이 찍힌 점',pts)
        if z1<z0*2:bad.append('벌려도 확대 안 됨 %s→%s'%(z0,z1))
        if pts!=0:bad.append('핀치 중 점이 찍힘')
        # 같이 움직이면 사진이 옮겨져야 함
        sc0=await pg.evaluate('document.getElementById("stage").scrollLeft')
        await t('touchStart',[(cx-30,cy),(cx+30,cy)])
        for k in range(1,6):await t('touchMove',[(cx-30-k*20,cy),(cx+30-k*20,cy)])
        await t('touchEnd',[]);await pg.wait_for_timeout(300)
        sc1=await pg.evaluate('document.getElementById("stage").scrollLeft');print('옮기기',sc0,'→',sc1)
        if abs(sc1-sc0)<30:bad.append('두 손가락 이동으로 사진이 안 옮겨짐')
        if await pg.evaluate('__vhs.P.t4.length')!=0:bad.append('이동 중 점이 찍힘')
        # 확대한 뒤 한 손가락으로 점 찍기(손 뗄 때)
        await t('touchStart',[(cx,cy)]);await t('touchEnd',[]);await pg.wait_for_timeout(200)
        n=await pg.evaluate('__vhs.P.t4.length');print('확대 후 점',n)
        if n!=1:bad.append('확대 후 점이 안 찍힘 %s'%n)
        # 확대 한도: 캔버스가 너무 커지면 폰에서 사진이 사라지므로 일정 크기 이하여야 함
        for _ in range(20):await pg.evaluate("document.getElementById('bZp').click()")
        cw=await pg.evaluate('[document.getElementById("cv").width,document.getElementById("cv").height]');print('최대 확대 캔버스',cw)
        if cw[0]*cw[1]>9.5e6 or max(cw)>7100:bad.append('확대 한도 초과 %s'%cw)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
