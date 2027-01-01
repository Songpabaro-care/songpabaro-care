# 📝 일요일 야간 입원 동의서: 카드 ⋯ → 카드에 있는 것만 채움 · 이번/다음 일요일 · 야간 시간은 이 기기가 기억 · 방에는 아무것도 안 씀 · 길어도 A4 한 장 (가짜 Firebase)
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/consent_t.py [--shots]
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{"songpa-baro-care":{"care_patients":{
 "h1":{"id":"h1","name":"초코","chartNo":"1187","species":"dog","breed":"말티즈","birth":"2015-01-01","sx":"F","neu":True,"bw":"3.42","category":"입원","dx":"췌장염 <b>","logs":[],"tasks":[]},
 "h2":{"id":"h2","name":"나비","species":"cat","category":"입원","logs":[],"tasks":[]}}}}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];wr=[]
        ctx=await b.new_context(viewport={'width':1180,'height':900},device_scale_factor=2 if '--shots' in sys.argv else 1)
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('request',lambda r:wr.append(r.url) if r.method in('PUT','PATCH','POST') and '/rooms/' in r.url else None)
        await pg.route(re.compile(r'^https://'),handle)
        await pg.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(2500)
        txt="document.getElementById('ctF').contentDocument.getElementById('pg').innerText"
        async def opn(i):
            await pg.evaluate("i=>{S.sel.care=i;render();pMore(i)}",i);await pg.click('#pmS [data-act=ctopen]');await pg.wait_for_timeout(300)
        async def pages():
            h=await pg.evaluate("'<!DOCTYPE html>'+document.getElementById('ctF').contentDocument.documentElement.outerHTML")
            q=await ctx.new_page();await q.set_content(h);d=await q.pdf(prefer_css_page_size=True);await q.close()
            return len(re.findall(rb'/Type\s*/Page\b(?!s)',d))
        fit="(()=>{const g=document.getElementById('ctF').contentDocument.getElementById('pg');return g.offsetHeight<=1118})()"
        S=await pg.evaluate("[[2027,0,1,10],[2027,0,3,22],[2027,0,4,3],[2027,0,4,10],[2027,11,31,9]].map(a=>ctSuns(new Date(...a).getTime()).map(ctMD).join())")
        check('금요일·일요일 밤·월요일 새벽·월요일 낮·연말의 일요일',S==['1월 3일,1월 10일','1월 3일,1월 10일','1월 3일,1월 10일','1월 10일,1월 17일','1월 2일,1월 9일'],S)
        await pg.wait_for_timeout(800);n0=len(wr);await opn('h1');t=await pg.evaluate(txt)
        check('카드의 이름·번호·품종·성별·체중·병명을 채움',all(x in t for x in['초코','1187','강아지 / 말티즈','살 / 암컷(중성화) / 3.42kg','췌장염 <b>']),t[:160])
        check('핵심 고지',all(x in t for x in['상주하지 않습니다','간호사만 근무','콜당직','처치가 늦어질 수']))
        check('야간 시간 기본값 (일요일 밤 9시 ~ 월요일 아침 9시)',bool(re.search(r'일요일 밤 9시 ~ .*월요일 아침 9시',t)))
        check('A4 한 장',await pages()==1 and await pg.evaluate(fit))
        if '--shots' in sys.argv:await pg.screenshot(path='/tmp/consent1.png');await pg.evaluate("document.getElementById('ctBox').scrollIntoView()");await pg.locator('#ctBox').screenshot(path='/tmp/consent2.png')
        await pg.select_option('#ctS [data-cth=a]','20');await pg.select_option('#ctS [data-cth=b]','8');await pg.click('#ctS [data-act=ctsun][data-v="1"]');t=await pg.evaluate(txt)
        nx=await pg.evaluate("ctMD(ctSuns()[1])")
        check('시간·다음 일요일이 글에 들어감',f'{nx} 일요일 저녁 8시' in t and '월요일 아침 8시' in t)
        await pg.fill('#ctS [data-ctf=why]','가나다라마바사 '*10);await pg.fill('#ctS [data-ctf=name]','아'*80);await pg.fill('#ctS [data-ctf=br]','강아지 / '+'긴품종'*24);await pg.fill('#ctS [data-ctf=age]','12살 / 수컷 '*7)
        check('글이 아주 길어도 한 장 (잘리지 않음)',await pages()==1 and await pg.evaluate(fit),await pg.evaluate("document.getElementById('ctF').contentDocument.documentElement.style.fontSize"))
        await pg.evaluate("window.PR=0;ctPrev();const W=document.getElementById('ctF').contentWindow;W.print=()=>{window.PR++};0");await pg.click('#ctS [data-act=ctprint]')
        check('[인쇄]는 동의서만 인쇄',await pg.evaluate("window.PR")==1)
        await pg.click('#ctS [data-act=ctclose]');await opn('h2');t=await pg.evaluate(txt)
        check('다시 열면 시간은 기억, 앞 환축 내용은 안 남음','저녁 8시' in t and '나비' in t and '가나다라' not in t and '고양이' in t and 'undefined' not in t and 'null' not in t)
        check('카드는 그대로',await pg.evaluate("find('care','h1').dx")=='췌장염 <b>')
        await pg.click('#ctS [data-act=ctclose]');await pg.wait_for_timeout(900)
        check('방에는 아무것도 안 씀',not [u for u in wr[n0:] if 'care_patients' in u],wr[n0:][:3])
        print('errors',errs);await b.close()
        sys.exit(0 if ok and not errs else 1)
asyncio.run(main())
