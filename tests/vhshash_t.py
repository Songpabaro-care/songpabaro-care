# 영상 지문(ahash): 같은 사진은 조금 잘라도 가깝고, 다른 사진은 멀리 나오는지 (vhs.html)
import asyncio,glob,os
from playwright.async_api import async_playwright
URL='file://'+os.path.abspath(os.path.join(os.path.dirname(__file__),'..','vhs.html'))
async def main():
    errs=[];bad=[]
    async with async_playwright() as p:
        ex=(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')+[None])[0]
        b=await p.chromium.launch(executable_path=ex,args=['--no-sandbox']);pg=await b.new_page()
        pg.on('pageerror',lambda e:errs.append(str(e)));await pg.goto(URL)
        r=await pg.evaluate("""()=>{
          const mk=(f,w=800,h=500,ox=0,oy=0,ww=800,hh=500)=>{const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');f(x);if(ox||oy||ww!==800){const d=document.createElement('canvas');d.width=ww;d.height=hh;d.getContext('2d').drawImage(c,ox,oy,ww,hh,0,0,ww,hh);return d}return c};
          const A=x=>{const g=x.createLinearGradient(0,0,800,500);g.addColorStop(0,'#111');g.addColorStop(1,'#eee');x.fillStyle=g;x.fillRect(0,0,800,500);x.fillStyle='#fff';x.beginPath();x.arc(300,250,120,0,7);x.fill();x.fillStyle='#000';x.fillRect(560,60,140,300)};
          const B=x=>{x.fillStyle='#ccc';x.fillRect(0,0,800,500);x.fillStyle='#222';x.fillRect(40,300,500,160);x.beginPath();x.arc(620,120,90,0,7);x.fill()};
          const h=a=>__vhs.ahash(a),ham=(a,b)=>{let n=0;for(let i=0;i<a.length;i++){let v=parseInt(a[i],16)^parseInt(b[i],16);while(v){n+=v&1;v>>=1}}return n};
          const a1=h(mk(A)),a2=h(mk(A,800,500,12,8,780,485)),b1=h(mk(B));
          return {same:ham(a1,a1),crop:ham(a1,a2),diff:ham(a1,b1),len:a1.length}}""")
        print(r)
        if r['len']!=64 or r['same']!=0:bad.append('지문 형식 이상')
        if r['crop']>40:bad.append('조금 잘랐는데 지문이 너무 달라짐 %s'%r['crop'])
        if r['diff']<r['crop']+20:bad.append('다른 사진인데 지문이 안 멀어짐 %s vs %s'%(r['diff'],r['crop']))
    print('bad',bad,'errors',errs)
asyncio.run(main())
