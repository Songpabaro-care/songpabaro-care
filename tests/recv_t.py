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
        check('rcRun 있음',await pg.evaluate("typeof rcRun==='function'"))
        # 실제 버튼 클릭: 예전엔 CPR 기록 열기(rcopen)와 이름이 겹쳐 "환축을 찾지 못했어요"만 떴어요
        await pg.evaluate("(()=>{window.fetch="+MODES['ok']+";qsRender();document.querySelector('#qs').classList.add('open');return 1})()")
        await pg.evaluate("(()=>{document.querySelector('#qsBody [data-act=rctest]').click();return 1})()");await pg.wait_for_timeout(1500)
        t=await pg.evaluate("document.querySelector('#sv')?document.querySelector('#sv').innerText:''")
        check('설정 버튼을 누르면 시험 결과 창이 떠요','직접 연결됐어요' in t)
        await pg.evaluate("document.querySelector('#sv')&&document.querySelector('#sv').remove()")
        for m,want in (('ok','직접 연결됐어요'),('cors','브라우저가 응답을 막았어요'),('down','닿지 않아요')):
            await pg.evaluate("(()=>{window.fetch="+MODES[m]+";return 1})()");await pg.evaluate("(()=>{rcRun();return 1})()");await pg.wait_for_timeout(1500)
            t=await pg.evaluate("document.querySelector('#sv')?document.querySelector('#sv').innerText:''")
            check(m+' → '+want,want in t)
            if m=='down': check('닿지 않을 때 이유 안내',('공유기가 막음' in t))
            await pg.evaluate("document.querySelector('#sv')&&document.querySelector('#sv').remove()")

        # ---- 사진 직접 전송: 성공하면 Firebase 안 거침 / 실패하면 Firebase 길로
        await pg.evaluate("(()=>{window.__d=[];window.fetch=(u,o)=>{if(String(u).includes('/photo')){window.__d.push({u:String(u),h:o.headers,n:o.body.length});return window.__dm==='ok'?Promise.resolve(new Response('{\"ok\":1}',{status:200})):Promise.reject(new TypeError('x'))}return Promise.reject(new TypeError('fb'))};return 1})()")
        await pg.evaluate("(()=>{window.__dm='ok';DB&&0;return 1})()") if False else await pg.evaluate("(()=>{window.__dm='ok';return 1})()")
        r=await pg.evaluate("(async()=>{const p={id:'x',name:'초코'},it={id:'i1',s:1,d:'data:image/jpeg;base64,/9j/AAAA'};PH.dfail=0;const ok=await phDirect(p,it,'12345');return {ok,d:window.__d[0]}})()")
        check('직접 전송 성공 → true',r['ok'] is True)
        check('주소 /photo · 토큰·메타 헤더',r['d']['u'].endswith('/photo') and 'X-SB-Token' in r['d']['h'] and 'X-SB-Meta' in r['d']['h'])
        check('메타에 번호·이름·ID 들어감',all(k in __import__('urllib.parse',fromlist=['x']).unquote(r['d']['h']['X-SB-Meta']) for k in ('"no":"12345"','초코','"id":"i1"')))
        await pg.evaluate("(()=>{window.__dm='no';return 1})()")
        r=await pg.evaluate("(async()=>{const p={id:'x',name:'초코'},it={id:'i2',s:2,d:'data:image/jpeg;base64,/9j/AAAA'};PH.dfail=0;const a=await phDirect(p,it,'12345'),n1=window.__d.length,b=await phDirect(p,it,'12345');return {a,b,same:window.__d.length===n1,dfail:PH.dfail>Date.now()}})()")
        check('직접 전송 실패 → false(Firebase로)',r['a'] is False)
        check('실패 뒤 2분간은 시도 안 하고 바로 false',r['b'] is False and r['same'] and r['dfail'])
        check('페이지 오류 없음 %s'%errs[:1],not errs)
        await b.close()
    # ---- 서버 쪽(pwsh 있을 때만)
    pw='/tmp/pwsh7/pwsh' if shutil.which('/tmp/pwsh7/pwsh') or __import__('os').path.exists('/tmp/pwsh7/pwsh') else shutil.which('pwsh')
    if pw:
        import os,shutil as sh,base64,urllib.parse as up
        sh.rmtree('/tmp/sbhome',ignore_errors=True)
        pr=subprocess.Popen([pw,'-NoProfile','-File','lab/sb-recv.ps1','-Prefix','http://127.0.0.1:18443/','-Origin','https://songpabaro-care.github.io','-MaxSec','40','-NoUpdate','-TestHome','/tmp/sbhome','-TestAuth'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(4)
        def rq(m,path,o=None):
            r=urllib.request.Request('http://127.0.0.1:18443'+path,method=m,headers=({'Origin':o} if o else {}))
            try: x=urllib.request.urlopen(r,timeout=5);return x.status,dict(x.headers),x.read()
            except urllib.error.HTTPError as e: return e.code,dict(e.headers),b''
        s,h,bd=rq('GET','/ping');check('서버 /ping 200 + ok',s==200 and json.loads(bd)['ok']==1)
        s,h,_=rq('OPTIONS','/ping','https://songpabaro-care.github.io');check('허용 출처 사전요청: 204·사설망 허가 헤더',s==204 and h.get('Access-Control-Allow-Private-Network')=='true' and h.get('Access-Control-Allow-Origin')=='https://songpabaro-care.github.io')
        s,h,_=rq('GET','/ping','https://evil.example');check('다른 출처엔 CORS 허용 안 줌',s==200 and 'Access-Control-Allow-Origin' not in h)
        s,h,_=rq('GET','/nope');check('없는 길은 404',s==404)
        def jwt(uid):
            e=lambda d:base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip('=')
            return e({'alg':'none'})+'.'+e({'user_id':uid})+'.'+'x'*60+'TESTOK'
        def post(path,body,tok,meta,o='https://songpabaro-care.github.io'):
            hd={'Origin':o,'Content-Type':'image/jpeg'}
            if tok: hd['X-SB-Token']=tok
            if meta is not None: hd['X-SB-Meta']=up.quote(json.dumps(meta,ensure_ascii=False),safe='')
            r=urllib.request.Request('http://127.0.0.1:18443'+path,data=body,method='POST',headers=hd)
            try: x=urllib.request.urlopen(r,timeout=8);return x.status,dict(x.headers)
            except urllib.error.HTTPError as e: return e.code,dict(e.headers)
        J=b'\xff\xd8\xff\xe0'+b'0'*500
        M={'no':'00123','nm':'초코','id':'abc123','t':1797687000000,'s':3}
        s,h=post('/photo',J,jwt('UID1234567890'),M);check('사진 받기 200',s==200)
        fs=[os.path.join(d,f) for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl]
        check('사진 폴더 이름_번호/날짜_시각_순번_ID.jpg',len(fs)==1 and fs[0].split('/')[-2]=='초코_123' and fs[0].endswith('_03_abc123.jpg') and open(fs[0],'rb').read()==J)
        import time as T
        def arch(ext,n):
            for _ in range(40):
                a=[os.path.join(d,f) for d,_,fl in os.walk('/tmp/sbhome/arch') for f in fl if f.endswith(ext)]
                if len(a)>=n: break
                T.sleep(.1)
            return a
        ar=arch('.jpg',1)
        check('백업 폴더에도 복사',len(ar)==1 and ar[0].split('/')[-1].startswith('초코_123_'))
        s,h=post('/photo',J,None,M);check('토큰 없으면 401',s==401)
        s,h=post('/photo',J,'a.b.c',M);check('가짜 토큰 401',s==401)
        s,h=post('/photo',b'hello world',jwt('UID1234567890'),M);check('JPEG 아니면 415',s==415)
        s,h=post('/photo',J,jwt('UID1234567890'),None);check('메타 없으면 400',s==400)
        s,h=post('/photo',J,jwt('UID1234567890'),{'nm':'x'});check('번호·ID 없으면 500(저장 안 함)',s==500)
        s,h=post('/photo',J,jwt('UID1234567890'),M);fs2=[os.path.join(d,f) for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl]
        check('같은 사진 다시 받으면 덮어씀(1장)',s==200 and len(fs2)==1)
        # ---- 🎥 동영상 (/video): mp4·webm, 승인된 기기만, 사진과 같은 폴더·백업
        def postv(body,tok,meta,ext,o='https://songpabaro-care.github.io'):
            hd={'Origin':o,'Content-Type':'video/'+(ext or 'mp4')}
            if tok: hd['X-SB-Token']=tok
            if ext: hd['X-SB-Ext']=ext
            if meta is not None: hd['X-SB-Meta']=up.quote(json.dumps(meta,ensure_ascii=False),safe='')
            r=urllib.request.Request('http://127.0.0.1:18443/video',data=body,method='POST',headers=hd)
            try: x=urllib.request.urlopen(r,timeout=8);return x.status,dict(x.headers)
            except urllib.error.HTTPError as e: return e.code,dict(e.headers)
        V=b'\x00\x00\x00\x18ftypmp42'+b'0'*3000; W=b'\x1a\x45\xdf\xa3'+b'0'*3000
        MV={'no':'00123','nm':'초코','id':'vid111','t':1797687100000,'s':1}
        s,h=postv(V,jwt('UID1234567890'),MV,'mp4');check('동영상(mp4) 받기 200',s==200)
        s,h=postv(W,jwt('UID1234567890'),dict(MV,id='vid222'),'webm');check('동영상(webm) 받기 200',s==200)
        vf=sorted(f for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl if f.endswith(('.mp4','.webm')))
        check('같은 환축 폴더에 날짜_시각_순번_ID.mp4/.webm',len(vf)==2 and vf[0].endswith('_01_vid111.mp4') and vf[1].endswith('_01_vid222.webm'))
        check('임시 파일(.tmp) 안 남음',not [f for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl if f.endswith('.tmp')])
        va=arch(('.mp4','.webm'),2)
        check('동영상도 백업 폴더에 복사',len(va)==2)
        s,h=postv(V,None,MV,'mp4');check('토큰 없으면 401',s==401)
        s,h=postv(W,jwt('UID1234567890'),MV,'mp4');check('확장자와 내용이 다르면 415',s==415)
        s,h=postv(V,jwt('UID1234567890'),MV,'exe');check('mp4·webm이 아니면 415',s==415)
        s,h=postv(b'',jwt('UID1234567890'),MV,'mp4');check('빈 내용이면 413(크기)',s in (411,413))
        s,h=postv(V,jwt('UID1234567890'),None,'mp4');check('메타 없으면 400',s==400)
        s,h=postv(V,jwt('UID1234567890'),{'nm':'x'},'mp4');check('번호·ID 없으면 500(저장 안 함)',s==500 and not [f for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl if f.endswith('.tmp')])
        s,h=postv(V,jwt('UID1234567890'),MV,'mp4',o='https://evil.example');check('다른 출처엔 CORS 허용 안 줌(받긴 함)',('Access-Control-Allow-Origin' not in h))
        # ---- 큰 동영상이 천천히 들어오는 동안에도 다른 요청을 받아요 (1/2)
        import socket
        def raw(body,ln,mt):
            k=socket.create_connection(('127.0.0.1',18443),timeout=12);k.sendall(('POST /video HTTP/1.1\r\nHost: 127.0.0.1:18443\r\nContent-Type: video/mp4\r\nX-SB-Token: %s\r\nX-SB-Ext: mp4\r\nX-SB-Meta: %s\r\nContent-Length: %d\r\n\r\n'%(jwt('UID1234567890'),up.quote(json.dumps(mt,ensure_ascii=False),safe=''),ln)).encode()+body);return k
        big=V+b'1'*300000;k=raw(big[:100000],len(big),dict(MV,id='slow1'));T.sleep(.5);t0=T.time();s,_,_=rq('GET','/ping');s2,_=post('/photo',J,jwt('UID1234567890'),dict(M,id='mid1'));dt=T.time()-t0
        check('동영상이 들어오는 중에도 다른 요청과 사진을 바로 받아요',s==200 and s2==200 and dt<2.5)
        k.sendall(big[100000:200000]);T.sleep(1.5);k.sendall(big[200000:]);a=k.recv(300);k.close()
        sf=[os.path.join(d,f) for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl if 'slow1' in f]
        check('천천히 온 동영상도 온전히 저장돼요',b' 200 ' in a and len(sf)==1 and open(sf[0],'rb').read()==big)
        k=raw(big[:50000],len(big),dict(MV,id='stop1'));T.sleep(7);s,_,_=rq('GET','/ping');left=[f for d,_,fl in os.walk('/tmp/sbhome/photo') for f in fl if f.endswith('.tmp') or 'stop1' in f]
        check('보내다 멈춘 동영상은 끊고 조각을 안 남겨요',s==200 and not left);k.close()
        pr.wait(timeout=60)
    else: print('SKIP 서버 쪽 시험(pwsh 없음)')
    print('ALL OK' if ok else 'SOME FAIL');sys.exit(0 if ok else 1)
asyncio.run(main())
