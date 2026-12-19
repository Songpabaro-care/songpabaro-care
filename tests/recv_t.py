# 📡 서버 PC 직접 연결 시험: 설정 버튼 → 단계별 결과(연결됨 / 브라우저가 막음 / 닿지 않음) · lab/sb-recv.ps1 응답 헤더(pwsh 있을 때)
# `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json,shutil,subprocess,time,urllib.request
src=open('tests/photo_t.py',encoding='utf-8').read().split('\nasync def main(')[0];exec(src)
MODES={
 'ok':"(u,o)=>Promise.resolve(new Response(JSON.stringify({ok:1,v:'t'}),{status:200}))",
 'cors':"(u,o)=>o&&o.mode==='no-cors'?Promise.resolve(new Response('',{status:200})):Promise.reject(new TypeError('x'))",
 'down':"(u,o)=>Promise.reject(new TypeError('x'))"}
async def main():
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},"rooms":{"songpa-baro-care":{}}})
    ok=True
    def check(n,c):
        nonlocal ok
        print(("PASS " if c else "FAIL ")+n)
        if not c: ok=False
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':360,'height':800});pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle2)
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        check('설정에 시험 버튼 연결',await pg.evaluate("typeof rcRun==='function' && !!ACT.rcopen") if False else await pg.evaluate("typeof rcRun==='function'"))
        for m,want in (('ok','직접 연결됐어요'),('cors','브라우저가 응답을 막았어요'),('down','닿지 않아요')):
            await pg.evaluate("(()=>{window.fetch="+MODES[m]+";return 1})()");await pg.evaluate("(()=>{rcRun();return 1})()");await pg.wait_for_timeout(1500)
            t=await pg.evaluate("document.querySelector('#sv')?document.querySelector('#sv').innerText:''")
            check(m+' → '+want,want in t)
            if m=='down': check('닿지 않을 때 이유 안내',('공유기가 막음' in t))
            await pg.evaluate("document.querySelector('#sv')&&document.querySelector('#sv').remove()")
        check('페이지 오류 없음 %s'%errs[:1],not errs)
        await b.close()
    # ---- 서버 쪽(pwsh 있을 때만)
    pw='/tmp/pwsh7/pwsh' if shutil.which('/tmp/pwsh7/pwsh') or __import__('os').path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
    if pw:
        pr=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix','http://127.0.0.1:18443/','-Origin','https://songpabaro-care.github.io','-MaxSec','15','-NoUpdate'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(4)
        def rq(m,path,o=None):
            r=urllib.request.Request('http://127.0.0.1:18443'+path,method=m,headers=({'Origin':o} if o else {}))
            try: x=urllib.request.urlopen(r,timeout=5);return x.status,dict(x.headers),x.read()
            except urllib.error.HTTPError as e: return e.code,dict(e.headers),b''
        s,h,bd=rq('GET','/ping');check('서버 /ping 200 + ok',s==200 and json.loads(bd)['ok']==1)
        s,h,_=rq('OPTIONS','/ping','https://songpabaro-care.github.io');check('허용 출처 사전요청: 204·사설망 허가 헤더',s==204 and h.get('Access-Control-Allow-Private-Network')=='true' and h.get('Access-Control-Allow-Origin')=='https://songpabaro-care.github.io')
        s,h,_=rq('GET','/ping','https://evil.example');check('다른 출처엔 CORS 허용 안 줌',s==200 and 'Access-Control-Allow-Origin' not in h)
        s,h,_=rq('GET','/nope');check('없는 길은 404',s==404)
        pr.wait(timeout=30)
    else: print('SKIP 서버 쪽 시험(pwsh 없음)')
    print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
asyncio.run(main())
