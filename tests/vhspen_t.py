# S펜: 누르고 뗄 때 점이 찍히고, 앞 점 위에서 펜이 흔들려도 새 점이 찍히는지 (vhs.html, 펜 이벤트를 흉내내서 확인)
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
async def main():
    ex=glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')[0]
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':420,'height':800},has_touch=True,is_mobile=True);pg=await ctx.new_page()
        await pg.goto('file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html')))
        open('/tmp/pen.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/pen.png');await pg.wait_for_timeout(400)
        # 펜 이벤트 흉내: PointerEvent(pointerType=pen)를 직접 발생
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+5,box['y']+5);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-5,box['y']+box['height']-5,steps=3);await pg.mouse.up();await pg.wait_for_timeout(300)
        box=await pg.locator('#cv').bounding_box()
        async def pen(x,y,jit=0):
            await pg.evaluate("""([x,y,j])=>{const c=document.getElementById('cv');const o=(t,dx)=>c.dispatchEvent(new PointerEvent(t,{pointerId:7,pointerType:'pen',isPrimary:true,button:0,buttons:1,clientX:x+dx,clientY:y,bubbles:true}));o('pointerdown',0);o('pointermove',j);o('pointermove',j*2);o('pointerup',j*2)}""",[x,y,jit])
            await pg.wait_for_timeout(100)
        await pen(box['x']+80,box['y']+80);await pen(box['x']+200,box['y']+120)
        await pen(box['x']+82,box['y']+81,7)   # 첫 점 위에서 펜이 7px 흔들림 (감도 이상 재현)
        n=await pg.evaluate('__vhs.P.t4.length');l=await pg.evaluate('__vhs.P.long.length');print('t4 점 수',n,'· 장축',l)
        bad=[]
        await pg.keyboard.press('6')   # 흰 점 단계(선택 단계)에서는 다른 단계 점도 잡힘 → 길게 누르면 노란 점이 지워졌음
        # 펜/손가락을 오래 눌러 contextmenu(우클릭)가 떠도 점이 지워지면 안 됨
        tp=await pg.evaluate("__vhs.P.t4[0]");z=await pg.evaluate('__vhs.z')
        await pg.evaluate("""([x,y])=>{const c=document.getElementById('cv');const o=(t,ty)=>c.dispatchEvent(new (ty||PointerEvent)(t,{pointerId:7,pointerType:'pen',isPrimary:true,button:0,buttons:1,clientX:x,clientY:y,bubbles:true,cancelable:true}));o('pointerdown');o('contextmenu',MouseEvent);o('pointerup')}""",[box['x']+tp[0]*z,box['y']+tp[1]*z])
        await pg.wait_for_timeout(100)
        n2=await pg.evaluate('__vhs.P.t4.length');print('길게 눌러 우클릭이 떠도 T4 점 수',n2)
        if n2!=2:bad.append('펜 길게 누르기로 T4 점이 지워짐 %s'%n2)
        if n!=2:bad.append('펜으로 T4 점 2개 안 찍힘 %s'%n)
        if l!=1:bad.append('앞 점 위에서 흔들린 펜이 새 점이 안 됨 %s'%l)
        print('bad',bad)
        await b.close()
asyncio.run(main())
