# 📏 척추 길의 첫 구간(T4 두 점)이 척추 방향과 많이 달라도, L'·S'·V' 선·눈금 방향이 꺾임 없이 부드럽게 이어지는지 (vhs.html · 길이·위치는 그대로)
import asyncio,glob,base64,os,math
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        png=await pg.evaluate("()=>{const c=document.createElement('canvas');c.width=800;c.height=500;const x=c.getContext('2d');x.fillStyle='#778';x.fillRect(0,0,800,500);return c.toDataURL('image/png').split(',')[1]}")
        open('/tmp/vhs_sm.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_sm.png');await pg.wait_for_timeout(400)
        # T4 두 점은 아래로 비스듬(약 34°), 그 뒤 척추 길은 거의 수평
        await pg.evaluate("()=>{const P=__vhs.P;P.t4=[[100,100],[130,120]];P.path=[[200,100],[300,100],[400,95]];P.seed=[]}")
        ang=lambda d:math.degrees(math.atan2(d[1],d[0]))
        d0=await pg.evaluate("__vhs.pdir(0)");dmid=await pg.evaluate("__vhs.pdir(30)");d1a=await pg.evaluate("__vhs.pdir(36)");d1b=await pg.evaluate("__vhs.pdir(37)");dend=await pg.evaluate("__vhs.pdir(150)")
        print('시작 방향 %.1f° · 중간 %.1f° · 꼭짓점 앞뒤 %.1f° %.1f° · 뒤쪽 %.1f°'%(ang(d0),ang(dmid),ang(d1a),ang(d1b),ang(dend)))
        if abs(ang(d1a)-ang(d1b))>3:bad.append('꼭짓점에서 방향이 갑자기 바뀜 %.1f→%.1f'%(ang(d1a),ang(d1b)))
        if ang(d0)>25:bad.append('시작 방향이 T4 두 점 방향(34°)을 거의 그대로 따라감 %.1f'%ang(d0))
        if abs(ang(dend))>12:bad.append('뒤쪽 방향이 이상함 %.1f'%ang(dend))
    print('bad',bad,'errors',errs)
asyncio.run(main())
