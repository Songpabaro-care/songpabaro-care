# 🐢 천천히 모드: Shift를 누르는 동안(또는 S) 점이 마우스보다 1/3(D 키로 1/2·1/4)만 움직이고, 켤 때 점이 튀지 않고, 끄면 마우스 위치로 돌아오는지 (vhs.html)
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
        open('/tmp/vhs_slow.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_slow.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        box=await pg.locator('#cv').bounding_box();z=await pg.evaluate('__vhs.z')
        X=box['x']+100;Y=box['y']+100
        async def click(dx,hold=None,key=None):
            await pg.mouse.move(X,Y);await pg.wait_for_timeout(30)
            if hold:await pg.keyboard.down('Shift')
            if key:await pg.keyboard.press(key)
            await pg.mouse.move(X+dx,Y,steps=5);await pg.wait_for_timeout(30)
            await pg.mouse.click(X+dx,Y)
            if hold:await pg.keyboard.up('Shift')
            await pg.wait_for_timeout(60)
            r=await pg.evaluate('__vhs.P.t4.map(q=>q[0])');await pg.keyboard.press('Control+z');await pg.wait_for_timeout(60);return r
        pg_x=lambda r:r[0] if r else None
        n=await click(60)
        s3=await click(60,hold=True)
        print('보통',n,'Shift',s3,'z',z)
        if not n or not s3:bad.append('점이 안 찍힘 %s %s'%(n,s3))
        else:
            base0=n[0]-60/z                          # 마우스를 안 움직였을 때 점 위치(원본 좌표)
            d=s3[0]-base0;exp=60/z/3
            if abs(d-exp)>0.6:bad.append('Shift: 1/3 만큼만 움직여야 하는데 %.1f (기대 %.1f)'%(d,exp))
            if abs(n[0]-base0-60/z)>0.6:bad.append('Shift 없이는 그대로여야 함')
        # S 로 켜 두기(현재 마우스 위치에서 이어서) + D 로 1/4
        await pg.keyboard.press('d');await pg.mouse.move(X,Y);await pg.wait_for_timeout(30);await pg.keyboard.press('s');await pg.wait_for_timeout(50)
        await pg.mouse.move(X+60,Y,steps=5);await pg.wait_for_timeout(30);await pg.mouse.click(X+60,Y);await pg.wait_for_timeout(60)
        s4=await pg.evaluate('__vhs.P.t4.map(q=>q[0])');await pg.keyboard.press('Control+z');await pg.keyboard.press('s');await pg.wait_for_timeout(60)
        if s4:
            d4=s4[0]-(n[0]-60/z);e4=60/z/4
            if abs(d4-e4)>0.6:bad.append('S+D: 1/4 이어야 하는데 %.1f (기대 %.1f)'%(d4,e4))
        else:bad.append('S 모드에서 점이 안 찍힘')
        # D 한 번 더 → 1/1.5 (조금만 느리게), S로 켜 두면 새로고침 해도 기억
        await pg.keyboard.press('d');await pg.mouse.move(X,Y);await pg.wait_for_timeout(30);await pg.keyboard.press('s');await pg.wait_for_timeout(50)
        await pg.mouse.move(X+60,Y,steps=5);await pg.wait_for_timeout(30);await pg.mouse.click(X+60,Y);await pg.wait_for_timeout(60)
        s15=await pg.evaluate('__vhs.P.t4.map(q=>q[0])');await pg.keyboard.press('Control+z');await pg.wait_for_timeout(60)
        if s15:
            d15=s15[0]-(n[0]-60/z);e15=60/z/1.5
            if abs(d15-e15)>0.6:bad.append('D: 1/1.5 이어야 하는데 %.1f (기대 %.1f)'%(d15,e15))
        else:bad.append('1/1.5 에서 점이 안 찍힘')
        keep=await pg.evaluate('localStorage.getItem("sb_vhs_slowon")+","+localStorage.getItem("sb_vhs_slow")')
        if keep!='1,1.5':bad.append('켜 둔 상태·속도를 기억 못 함 %s'%keep)
        await pg.keyboard.press('s');await pg.wait_for_timeout(50)
        if await pg.evaluate('localStorage.getItem("sb_vhs_slowon")')!='0':bad.append('S로 끄면 꺼져야 함')
        off=await click(60)
        if not off or abs(off[0]-n[0])>0.6:bad.append('끄고 나면 원래대로여야 함 %s'%off)
        hint=await pg.content()
        if 'Shift를 누르는 동안' not in hint:bad.append('앱 안 설명이 없음')
    print('bad',bad,'errors',errs)
asyncio.run(main())
