# 📐 측정 창 T4 찾는 법 안내: T4 단계 안내문에 T1·3칸 뒤 설명이 있고, '더 보기' 안에 T4 찾는 법이 들어 있는지 (vhs.html · 저장소 폴더에서 file:// 로 열어 실행)
import asyncio,os,glob
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0];b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1300,'height':900});pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        await pg.click('#bModeQ');await pg.click('#steps button >> nth=0');h=await pg.inner_text('#msg');print('빠른',h)
        if 'T1' not in h or 'T4' not in h or '3칸' not in h:bad.append('T4 단계 안내에 T1·3칸 설명 없음: '+h)
        await pg.click('#bModeP');await pg.click('#steps button >> nth=0');ph=await pg.inner_text('#msg');print('정밀',ph)
        if 'T1' not in ph:bad.append('정밀 방식 안내에 T1 설명 없음: '+ph)
        if await pg.is_visible('#t4guide'):bad.append('더 보기를 열기 전에 안내가 보임')
        await pg.click('details.more summary')
        if not await pg.is_visible('#t4guide'):bad.append('더 보기 안에 T4 찾는 법이 안 보임')
        t=await pg.inner_text('#t4guide')
        for k in('C6','C7','T1','T4','T13','T11','이행 척추'):
            if k not in t:bad.append('T4 찾는 법에 빠진 말 '+k)
        await b.close()
    print('bad',bad);print('errors',errs)
asyncio.run(main())
