# 📏 자동 눈금: 한 칸 간격이 진짜(46px)의 2배(92px)로 잡히지 않는지(가장 센 봉우리가 2배 간격일 때), 간격 좁게/넓게 버튼이 간격을 바꾸는지 (vhs.html)
import asyncio,glob,base64,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await (await b.new_context(viewport={'width':1300,'height':900})).new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        # 가짜 척추: 칸 길이 46px, 사이 틈 6px. 짝수 번째 틈은 깊고 홀수 번째는 얕아서 92px 간격이 가장 세게 보이는 모양
        png=await pg.evaluate("""()=>{const c=document.createElement('canvas');c.width=900,c.height=400;const x=c.getContext('2d');x.fillStyle='#3a3a3a';x.fillRect(0,0,900,400);x.fillStyle='#cfcfcf';x.fillRect(0,170,900,60);
 for(let k=0;k<18;k++){const gx=100+k*46;x.fillStyle=k%2?'#9a9a9a':'#1a1a1a';x.fillRect(gx-3,170,6,60)}return c.toDataURL('image/png').split(',')[1]}""")
        open('/tmp/vhs_tk.png','wb').write(base64.b64decode(png))
        await pg.set_input_files('#file','/tmp/vhs_tk.png');await pg.wait_for_timeout(400)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+2,box['y']+2);await pg.mouse.down();await pg.mouse.move(box['x']+box['width']-2,box['y']+box['height']-2,steps=4);await pg.mouse.up();await pg.wait_for_timeout(200)
        await pg.evaluate("()=>{const P=__vhs.P;P.t4=[[100,200],[400,200]];P.path=[];P.seed=[]}")
        await pg.click('#bAuto');await pg.wait_for_timeout(300)
        per=await pg.evaluate('__vhs.atPeriod');print('자동 간격',per)
        if per is None or not(40<=per<=52):bad.append('한 칸 간격이 46px 근처여야 하는데 %s'%per)
        await pg.click('#bAutoN');await pg.click('#bAutoN');await pg.click('#bAutoN');await pg.wait_for_timeout(200);n1=await pg.evaluate('__vhs.atPeriod')
        await pg.click('#bAutoW');await pg.click('#bAutoW');await pg.click('#bAutoW');await pg.click('#bAutoW');await pg.click('#bAutoW');await pg.click('#bAutoW');await pg.wait_for_timeout(200);w1=await pg.evaluate('__vhs.atPeriod')
        print('좁게',n1,'넓게',w1)
        if per and n1 and w1 and not(n1<per<w1):bad.append('간격 좁게/넓게 버튼이 간격을 안 바꿈 %s %s %s'%(n1,per,w1))
        await pg.click('#bAuto');await pg.wait_for_timeout(200)
        await pg.click('#bAutoW',modifiers=['Shift']);await pg.wait_for_timeout(200);fs=await pg.evaluate('__vhs.atPeriod')
        await pg.click('#bAuto');await pg.click('#bAutoW');await pg.wait_for_timeout(200);fn=await pg.evaluate('__vhs.atPeriod')
        print('Shift 넓게',fs,'보통 넓게',fn)
        if not(per<=fs<=fn and fs<fn):bad.append('Shift는 더 잘게(0.2%) 움직여야 함 %s %s %s'%(per,fs,fn))
    print('bad',bad,'errors',errs)
asyncio.run(main())
