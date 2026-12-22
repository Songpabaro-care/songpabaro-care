# 📸 사진 먼저 찍고 환축 고르기: 미분류 칸에 담기 → 환축 카드 눌러 옮기면 서버 PC로 · 바로가기(#phq)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main():')[0];exec(src)
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"h1":{"id":"h1","name":"보리","chartNo":"0012345","species":"dog","cat":"입원"},"h2":{"id":"h2","name":"콩이","chartNo":"0099","species":"cat","cat":"입원"}}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1180,'height':900})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await ctx.add_init_script("try{localStorage.setItem('sbok','1')}catch(e){}")
        await pg.goto('http://127.0.0.1:8123/index.html#phq',wait_until='domcontentloaded');await pg.wait_for_timeout(1200)
        check('shortcut opens fast (1.2s, 승인된 기기)',await pg.evaluate("$('#phM')&&$('#phM').classList.contains('open')&&$('#phS').textContent.includes('먼저 찍고')"))
        await pg.evaluate("PH.gap=100;PH.tries=20;PH.dfail=Date.now()+1e9")
        files=await pg.evaluate_handle(MK)
        await pg.evaluate("async f=>{await phAdd(PHQ,[...f],'__q')}",files);await pg.wait_for_timeout(400)
        check('2 queued, nothing sent',await pg.evaluate("phqN()===2")and not any('PHOTO-PUT' in x for x in LOG))
        check('patients listed',await pg.evaluate("document.querySelectorAll('.phqp').length===2"))
        check('badge',await pg.evaluate("document.getElementById('phqBdg').textContent==='2'"))
        await pg.evaluate("phList(PHQ)[0].use=true;phDraw()")
        await pg.click('.phqp[data-id=h1]');await pg.wait_for_timeout(1500)
        check('moved 1 to 보리',await pg.evaluate("phqN()===1&&phList(find('care','h1')).length===1"))
        check('sent to server',any('PHOTO-PUT' in x for x in LOG) and '12345' in SRV['files'])
        check('card count',await pg.evaluate("phCnt(find('care','h1'))===1"))
        print('errors',errs);ok=ok and not errs
        await b.close()
    sys.exit(0 if ok else 1)
asyncio.run(main())
