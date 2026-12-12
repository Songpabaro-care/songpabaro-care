# 눈금 고치기: 휜 척추에서 경계 점을 찍으면 눈금이 그 점들을 정확히 지나가는지, [눈금 고치기]↔[눈금 완료] 버튼 흐름 (vhs.html)
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#889';x.fillRect(0,0,800,500);x.fillStyle='#ccd';
          const C=k=>{const X=100+k*34;return[X,100+(X-100)*(X-100)/600]};for(let k=0;k<14;k++){const q=C(k);x.fillRect(q[0]-12,q[1]-12,24,24)}return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhs_fix.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_fix.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+3,box['y']+3);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-3,box['y']+box['height']-3,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        z=await pg.evaluate('__vhs.z');box=await pg.locator('#cv').bounding_box()
        async def c(x,y):await pg.mouse.click(box['x']+x*z,box['y']+y*z)
        C=lambda k:(100+k*34,100+(100+k*34-100)**2/600)
        await c(*C(-0.5));await c(*C(2.5))                      # T4 + 방향
        if await pg.locator('#steps button.fix').count()!=1:bad.append('눈금 고치기 버튼 없음')
        vis=await pg.evaluate('(()=>{const f=document.getElementById("fixFab");const r=f.getBoundingClientRect(),s=document.getElementById("stage").getBoundingClientRect();return !f.hidden&&r.width>40&&r.top>=s.top&&r.right<=s.right+1})()')
        if not vis:bad.append('사진 위 떠 있는 고치기 버튼이 안 보임')
        await pg.click('#fixFab');await pg.wait_for_timeout(100)
        on=await pg.inner_text('#steps button.on');print('고치기 중 선택 칩:',on)
        if '경계' not in on:bad.append('고치기를 눌러도 경계 단계가 안 됨 %s'%on)
        seeds=[C(k+0.5) for k in range(7)]
        for q in seeds:await c(*q)
        # 점이 찍힌 경계 위치와 눈금이 정확히 만나는지: 각 경계 점에서 가장 가까운 눈금까지 거리
        d=await pg.evaluate('''(S)=>{let w=0;S.forEach(q=>{let m=1e9;for(let i=0;i<40;i++){const t=__vhs.tick(i);if(!t)break;m=Math.min(m,Math.hypot(t[0]-q[0],t[1]-q[1]))}w=Math.max(w,m)});return w}''',[list(q) for q in seeds])
        print('경계 점과 눈금 최대 거리',round(d,2))
        if d>1.5:bad.append('눈금이 찍은 경계를 안 지남 %s'%d)
        tm=await pg.evaluate('__vhs.ticksMeta()')
        if not tm or not tm['fixed'] or tm['seeds']!=7:bad.append('고친 눈금이 저장용에 반영 안 됨 %s'%(tm and (tm['seeds'],tm['fixed'])))
        await pg.keyboard.press('f');await pg.wait_for_timeout(100)
        on=await pg.inner_text('#steps button.on');print('완료 후 선택 칩:',on)
        if '장축' not in on:bad.append('눈금 완료 뒤 장축으로 안 돌아감 %s'%on)
    print('bad',bad,'errors',errs)
asyncio.run(main())
