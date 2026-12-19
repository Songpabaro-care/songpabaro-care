# 🪄 영상 칸·번호 칸 자동 제안(vhsAuto): 가짜 IntoPACS 모양 캡처(가짜 글씨·가짜 영상)로 칸이 제대로 잡히는지 — 모니터 전체 사진 + 인투팍스 창만 찍은 사진(번호 머리글이 영상 바로 왼쪽) (index.html 단독 · 8123 서버 필요)
import re,glob,asyncio
from playwright.async_api import async_playwright
JS="""()=>{const c=document.createElement('canvas');c.width=1200;c.height=700;const x=c.getContext('2d');
 x.fillStyle='#dfe3e8';x.fillRect(0,0,1200,700);x.fillStyle='#b8c0cc';for(let i=0;i<5;i++)x.fillRect(10,60+i*110,90,90);
 x.fillStyle='#000';x.fillRect(120,40,1060,620);x.fillStyle='#889';for(let i=0;i<8;i++)x.fillRect(135,70+i*70,60,50);x.fillStyle='#667';for(let i=0;i<12;i++)x.fillRect(215,200+i*30,34,22);
 const gr=x.createRadialGradient(760,340,40,760,340,300);gr.addColorStop(0,'#c8d0d8');gr.addColorStop(1,'#4a5560');x.fillStyle=gr;x.fillRect(480,90,560,520);
 x.fillStyle='#fff';x.font='bold 22px sans-serif';x.fillText('TESTNAME M 012Y',310,70);x.fillText('00001234',310,98);x.fillText('55501',310,126);
 x.fillStyle='#ddd';x.font='16px sans-serif';x.fillText('TEST HOSPITAL 2026-01-01',1000,70);x.fillText('Z 1.0  W 255  L 128',1000,645);
 return vhsAuto(c)}"""
JSW="""(win)=>{const c=document.createElement('canvas');c.width=920;c.height=900;const x=c.getContext('2d');
 x.fillStyle='#d8dde3';x.fillRect(0,0,920,562);x.fillStyle='#e9edf1';x.fillRect(0,20,920,230);
 x.fillStyle='#000';x.fillRect(12,257,896,643);x.fillStyle='#8a929c';x.fillRect(20,300,76,70);x.fillRect(20,390,76,70);
 x.fillStyle='#707880';for(let i=0;i<8;i++)x.fillRect(110,300+i*34,46,24);
 const gr=x.createRadialGradient(530,420,30,530,420,300);gr.addColorStop(0,'#c8d0d8');gr.addColorStop(1,'#4a5560');x.fillStyle=gr;x.fillRect(250,273,560,627);
 x.fillStyle='#fff';x.font='13px sans-serif';x.fillText('tt tt F 012Y',160,306);x.fillText('00012345',160,326);x.fillText('55501',160,346);
 x.fillStyle='#ddd';x.fillText('TEST HOSPITAL',820,330);x.fillText('2026-01-01',820,380);
 return vhsAuto(c,win)}"""
async def main():
    bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);ctx=await b.new_context(viewport={'width':1300,'height':800});pg=await ctx.new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await ctx.route(re.compile(r'^https://cdn\.jsdelivr\.net/'),lambda r:r.abort())
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),lambda r:r.abort())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        r=await pg.evaluate(JS);print(r)
        if not r or not r.get('s') or not r.get('n'):bad.append('칸을 못 잡음 %s'%r)
        else:
            s,n=r['s'],r['n'];W,H=1200,700
            sx,sy,sw,sh=s['fx']*W,s['fy']*H,s['fw']*W,s['fh']*H;nx,ny,nw,nh=n['fx']*W,n['fy']*H,n['fw']*W,n['fh']*H
            if not(abs(sx-480)<40 and abs(sy-90)<40 and abs(sx+sw-1040)<40 and abs(sy+sh-610)<40):bad.append('영상 칸 어긋남 %s'%[sx,sy,sw,sh])
            if not(nx<=312 and ny<=55 and nx+nw>=420 and ny+nh>=130 and nx>=250 and nw<400):bad.append('번호 칸 어긋남 %s'%[nx,ny,nw,nh])
        # 인투팍스 창만 찍은 사진: 번호 칸이 머리글(영상 바로 왼쪽)을 덮고, 영상 칸은 영상(250~810)을 거의 다 잡고 둘이 거의 안 겹쳐야 함
        w=await pg.evaluate(JSW,True);print('창 사진',w)
        if not w or not w.get('s') or not w.get('n'):bad.append('창 사진 칸을 못 잡음 %s'%w)
        else:
            s,n=w['s'],w['n'];W,H=920,900
            sx,sw=s['fx']*W,s['fw']*W;nx,ny,nw,nh=n['fx']*W,n['fy']*H,n['fw']*W,n['fh']*H
            if not(nx<=160 and nx+nw>=246 and ny<=300 and ny+nh>=350):bad.append('창 사진 번호 칸이 머리글을 못 덮음 %s'%[nx,ny,nw,nh])
            if not(abs(sx-250)<40 and abs(sx+sw-810)<40):bad.append('창 사진 영상 칸 어긋남 %s'%[sx,sw])
            if nx+nw>sx+1:bad.append('창 사진 번호 칸과 영상 칸이 겹침(영상 모서리가 검게 가려짐) %s'%[nx+nw,sx])
            if nx+nw>sx+0.1*sw:bad.append('번호 칸이 영상 쪽으로 너무 넓음 %s'%[nx+nw,sx])
        e=await pg.evaluate("()=>{const c=document.createElement('canvas');c.width=600;c.height=400;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,600,400);return vhsAuto(c)}")
        if e is not None:bad.append('검은 뷰어가 없는 화면인데 칸을 제안함 %s'%e)
        await b.close()
    print('bad',bad,'errors',errs)
asyncio.run(main())
