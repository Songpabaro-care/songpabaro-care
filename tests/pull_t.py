# 🔁 환축 등록 창의 '외래·입원 환축 불러오기' 검색칸: 한글을 치는 동안 칸을 새로 만들지 않아 글자가 자모로 풀리지 않는지 (가짜 Firebase)
import re,asyncio,sys,os
import importlib.util as iu
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'echo_t.py'),encoding='utf-8').read().split('asyncio.run')[0]
E=iu.module_from_spec(iu.spec_from_loader('E',loader=None));E.__file__=os.path.join(os.path.dirname(os.path.abspath(__file__)),'echo_t.py');exec(compile(src,'echo_t','exec'),E.__dict__)
from playwright.async_api import async_playwright
async def main():
    mk=lambda i,n,no:{"id":i,"name":n,"chartNo":no,"species":"dog","room":"외래","category":"외래","logs":[],"adm":"2026-12-10"}
    E.DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"x","ok":True}},
      "rooms":{"songpa-baro-care":{"care_patients":{"a":mk("a","모리","2496"),"b":mk("b","베리","11904"),"c":mk("c","호피","8454")},"checkup_patients":{}}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n);ok=ok and bool(c)
    async with async_playwright() as p:
        b=await p.chromium.launch(**({'executable_path':'/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}));errs=[]
        ctx=await b.new_context(viewport={'width':430,'height':900});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),E.handle)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('checkup')");await pg.wait_for_timeout(800)
        await pg.evaluate("load('care')");await pg.wait_for_timeout(1200)
        await pg.evaluate("openP('checkup')");await pg.wait_for_timeout(500)
        n0=await pg.evaluate("document.querySelectorAll('#pullL .pi').length")
        check('list shows 3 care patients',n0==3)
        await pg.evaluate("document.getElementById('pullQ').dataset.same='1'")
        # 한글 조합 중(ㅁ→모→몰→모리 …)에 칸이 그대로여야 함
        cdp=await ctx.new_cdp_session(pg);await pg.focus('#pullQ')
        steps=[('ㅁ',1),('모',1),('몰',1)]
        for t,n in steps:
            await cdp.send('Input.imeSetComposition',{'text':t,'selectionStart':len(t),'selectionEnd':len(t)});await pg.wait_for_timeout(120)
            same=await pg.evaluate("(()=>{const i=document.getElementById('pullQ');return !!i&&i.dataset.same==='1'&&document.activeElement===i})()")
            check(f'composing "{t}": same input, still focused',same)
        await cdp.send('Input.insertText',{'text':'모리'});await pg.wait_for_timeout(200)
        v=await pg.evaluate("document.getElementById('pullQ').value")
        check('typed 모리 stays 모리 (not split)',v=='모리')
        check('list filtered to 모리',await pg.evaluate("[...document.querySelectorAll('#pullL .pi b')].map(x=>x.textContent).join()")=='모리')
        await pg.fill('#pullQ','8454');await pg.wait_for_timeout(200)
        check('number search works',await pg.evaluate("[...document.querySelectorAll('#pullL .pi b')].map(x=>x.textContent).join()")=='호피')
        await pg.fill('#pullQ','없는이름');await pg.wait_for_timeout(200)
        check('no match message',await pg.evaluate("/없어요/.test(document.getElementById('pullL').textContent)"))
        await pg.fill('#pullQ','');await pg.wait_for_timeout(200)
        await pg.click('#pullL .pi[data-id=b]');await pg.wait_for_timeout(1200)
        check('pull button still makes the card',await pg.evaluate("(S.p.checkup||[]).some(x=>x.name==='베리')"))
        print('errors',errs);check('no page errors',not errs)
        await b.close()
    print('ALL OK' if ok else 'SOME FAILED')
asyncio.run(main())
