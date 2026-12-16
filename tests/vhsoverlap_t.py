# 겹친 점: 장축 점 위에 VLAS·단축 점을 찍어도 새 점이 찍히는지 (vhs.html)
import asyncio,glob,os,base64
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        open('/tmp/vhs_ov.png','wb').write(base64.b64decode(await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#667';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}""")))
        await pg.set_input_files('#file','/tmp/vhs_ov.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        await c(60,100);await c(400,100)            # T4
        await c(200,250);await c(400,300)           # 장축
        await c(200,250);await c(400,300)           # 단축 (장축 점과 정확히 겹침)
        await c(400,330)                            # VLAS: 끝점만 (시작은 장축 시작점 공유)
        n=await pg.evaluate('({l:__vhs.P.long.length,s:__vhs.P.short.length,v:__vhs.P.vlas.length})');print(n)
        if n!={'l':2,'s':2,'v':2}:bad.append('겹친 점이 안 찍힘 %s'%n)
        v=await pg.evaluate('__vhs.P.vlas');print(v)
        if abs(v[0][0]-200)>1 or abs(v[1][0]-400)>1:bad.append('VLAS 시작점 공유 이상 %s'%v)
        await pg.keyboard.press('Backspace');await pg.wait_for_timeout(100)
        if await pg.evaluate('__vhs.P.vlas.length')!=0:bad.append('되돌리기가 VLAS를 한 번에 못 지움')
        # 눈금 고치기: 가까이 두 번 눌러도 같은 뼈에는 눈금이 하나만 생기고(두 번 찍힘 방지), 끌면 그 점만 옮겨짐
        await pg.keyboard.press('6')
        for k in range(4):await c(300+k*9/z,150)
        s=await pg.evaluate('({p:__vhs.P.seed,n:__vhs.P.seedN})');print('가까운 경계 점',s['n'])
        if len(s['p'])!=len(s['n']) or len(set(s['n']))!=len(s['n']) or not s['p']:bad.append('같은 번호 눈금이 두 개 %s'%s['n'])
        if abs(s['p'][-1][0]-(300+27/z))>2:bad.append('마지막에 누른 자리가 반영되지 않음 %s'%s['p'][-1])
        cnt=len(s['p']);last=s['p'][-1]
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+last[0]*z,box['y']+last[1]*z);await pg.mouse.down();await pg.mouse.move(box['x']+last[0]*z,box['y']+last[1]*z+40,steps=4);await pg.mouse.up()
        b1=await pg.evaluate('__vhs.P.seed');print('끌기 뒤 점 수',len(b1))
        if len(b1)!=cnt:bad.append('끌기가 점을 늘림 %s'%len(b1))
        if not any(abs(q[1]-(last[1]+40/z))<8 for q in b1):bad.append('끌어도 점이 안 옮겨짐')
        # 모든 단계가 찼으면 겹친 점은 끌어서 옮길 수 있어야 함(맨 위 단계가 잡힘)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
