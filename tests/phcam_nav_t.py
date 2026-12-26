# 📸 촬영 버튼이 폰 아래 내비게이션 바(약 48px)에 안 가려지는지 · 여러 폰 크기 (바 높이를 0으로 알려 주는 폰 = 이 테스트 환경과 같음)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
NAV=48
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012346","species":"dog","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);errs=[]
        async def one(nm,w,h,touch):
            ctx=await b.new_context(viewport={'width':w,'height':h},permissions=['camera'],has_touch=touch,is_mobile=touch)
            pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
            await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
            await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
            await pg.evaluate("phOpen('care','h1')");await pg.wait_for_timeout(500)
            await pg.evaluate("$('#phC')&&$('#phC').style.display==='flex'||phCamOpen()");await pg.wait_for_timeout(1500)
            # 플래시 버튼까지 있는 폰 흉내
            await pg.evaluate("phCamFocus({getVideoTracks:()=>[{getCapabilities:()=>({torch:true}),applyConstraints:()=>Promise.resolve()}]},$('#phCv'))")
            r=await pg.evaluate("(()=>{const R=e=>{const q=e.getBoundingClientRect();return[q.left,q.top,q.right,q.bottom].map(Math.round)};return {sh:R($('#phCsh')),ok:R(document.querySelector('[data-act=phcx]')),m:[...document.querySelectorAll('#phCm button')].map(R),v:R($('#phCw')),W:innerWidth,H:innerHeight}})()")
            print(nm,r);lim=r['H']-(NAV if touch else 0)
            check(nm+': 촬영·완료 버튼이 아래 바 위에 있음',r['sh'][3]<=lim and r['ok'][3]<=lim)
            check(nm+': 버튼이 화면 밖으로 안 나감',all(q[0]>=0 and q[2]<=r['W'] and q[1]>=0 for q in r['m']+[r['sh'],r['ok']]))
            check(nm+': 모드 버튼 글자가 세로로 안 찌그러짐',all(q[3]-q[1]<=44 for q in r['m']))
            check(nm+': 카메라 화면이 남아 있음',r['v'][3]-r['v'][1]>=100)
            await pg.screenshot(path=f'/tmp/nav_{w}x{h}.png');await ctx.close()
        await asyncio.gather(one('작은 폰',360,640,True),one('갤럭시 360',360,780,True),one('갤럭시 412',412,915,True))
        await asyncio.gather(one('접는 폰 좁은 화면',344,882,True),one('폰 가로',780,360,True),one('PC',1280,800,False))
        await b.close();print('errors',errs)
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
