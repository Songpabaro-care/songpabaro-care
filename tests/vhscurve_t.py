# 휘어진 척추: 길 점(5단계)을 찍으면 눈금이 휘어진 길을 따라가 칸 수가 맞는지 (vhs.html)
import asyncio,glob,base64,os,math
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        # 척추: 반지름 600 원호, 호 길이 30px마다 칸 (눈금 틈 4px)
        js="""()=>{const c=document.createElement('canvas');c.width=900;c.height=500;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,900,500);x.fillStyle='#ccd';const R=600,cx=450,cy=700;
        for(let i=0;i<28;i++){const a0=-Math.PI/2-0.6+i*30/R,a1=a0+26/R,am=(a0+a1)/2;x.save();x.translate(cx+R*Math.cos(am),cy+R*Math.sin(am));x.rotate(am+Math.PI/2);x.fillRect(-13,-20,26,40);x.restore()}
        return c.toDataURL('image/png').split(',')[1]}"""
        open('/tmp/vhs_curve.png','wb').write(base64.b64decode(await pg.evaluate(js)))
        await pg.set_input_files('#file','/tmp/vhs_curve.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        def pt(i):a=-math.pi/2-0.6+(i*30+13)/600;return(450+600*math.cos(a),700+600*math.sin(a))
        # T4 = 0번 칸 시작, 방향 = 4번 칸 중심 (직선이면 곡선에서 벗어남)
        a=-math.pi/2-0.6;t4=(450+600*math.cos(a),700+600*math.sin(a))
        await c(*t4);await c(*pt(4))
        await c(*pt(0)[:1],pt(0)[1]+120) if False else None
        # 긴 축: 호를 따라 5칸 길이 = 150px 직선 거리가 아닌 길이를 줘야 해서 점 두 개를 호 길이 150 떨어진 곳에
        await c(300,420);await c(*pt(5))   # 길이는 직선 거리 약 150
        L=await pg.evaluate('(()=>{const l=__vhs.P.long;return Math.hypot(l[0][0]-l[1][0],l[0][1]-l[1][1])})()')
        # 직선 방향으로만 하면 (길 점 없음)
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        no_path=await pg.inner_text('#msg')
        # 5단계 길 점 4개 찍기
        await pg.keyboard.press('5')
        for i in (8,12,16,20):await c(*pt(i))
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        msg=await pg.inner_text('#msg');print('길 점 없음:',no_path[:40]);print('길 점 있음:',msg[:60])
        import re
        m=re.search(r'약 (\d+)px',msg);per=int(m.group(1)) if m else 0
        if abs(per-30)>3:bad.append('칸 간격 %s (30 기대)'%per)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
