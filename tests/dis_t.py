# 퇴원 명단은 요약만 방에: 퇴원하면 요약(slim)만 discharged_patients, 전체는 disq → 서버 PC가 가져감 · 복원은 방 disq/기억 → 없으면 labreq dis-ID → labx · 서버 못 올리면 전체를 명단에 그대로 · 옛 전체 기록 복원 — `python3 -m http.server 8123` 후 실행
import asyncio,re,sys,json,time
src=open('tests/ckrep_t.py',encoding='utf-8').read().split('async def main(')[0];exec(src)
ROOM='songpa-baro-care'
async def main():
    bad=[];now=int(time.time()*1000)
    def pat(i,nm,no): return {"id":i,"name":nm,"chartNo":no,"species":"dog","category":"입원","adm":"2026-12-09","logs":[{"id":"l%d"%(now-5*86400000),"time":"09:00","d":"2026-12-05","text":"밥 먹음 "+nm}]*3,"tasks":[{"id":"t1","name":"IV"}],"dx":"췌장염","room":"A1"}
    DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"폰","ok":True}},
      "rooms":{ROOM:{"care_patients":{"h1":pat("h1","보리","101"),"h2":pat("h2","콩이","102"),"h3":pat("h3","나비","103")},
        "discharged_patients":{"old1":{**pat("old1","옛날이","900"),"dischargedAt":"12/09 10:00","dischargedTs":now-3600000}}}}})
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[]
        ctx=await b.new_context(viewport={'width':1280,'height':1100})
        pg=await ctx.new_page();pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.route(re.compile(r'https://.*(googleapis|firebasedatabase)'),handle)
        R=DB['rooms'][ROOM];ARCH_DIR={}
        async def fake_server():  # 서버 PC 흉내: disq 가져가기 · labreq dis-ID 에 답하기
            while True:
                await asyncio.sleep(0.4)
                if MODE.get('server')=='off': continue
                for k,v in list((R.get('labreq') or {}).items()):
                    if k.startswith('dis-'):
                        i=k[4:];setp('/labx/%s/%s'%(ROOM,k),{"t":1,"n":1,"rec":ARCH_DIR[i]} if i in ARCH_DIR else {"t":1,"n":0});R['labreq'].pop(k,None)
                if MODE.get('take'):
                    for k,v in list((R.get('disq') or {}).items()): ARCH_DIR[k]=v;R['disq'].pop(k,None)
        MODE={'server':'on','take':False};srv=asyncio.create_task(fake_server())
        await pg.goto('http://127.0.0.1:8123/index.html',wait_until='domcontentloaded');await pg.wait_for_timeout(3500)
        await pg.evaluate("setRoom('care')");await pg.wait_for_timeout(1200)
        # 1) 퇴원: 방 명단엔 요약만, 전체는 disq
        await pg.evaluate("discharge('h1')");await pg.wait_for_timeout(1500)
        d=R['discharged_patients'].get('h1');print('slim',d)
        bad+=[] if d and d.get('slim')==1 and d.get('name')=='보리' and d.get('chartNo')=='101' and 'logs' not in d and 'tasks' not in d and d.get('dischargedTs') else ['slim entry']
        q=R.get('disq',{}).get('h1');bad+=[] if q and len(q.get('logs',[]))==3 and q.get('tasks') else ['disq full']
        sz=len(json.dumps(d,ensure_ascii=False));print('slim bytes',sz,'full bytes',len(json.dumps(q,ensure_ascii=False)))
        # 방에 남은 전체 기록 목록(옛 기록)도 계속 보임
        names=await pg.evaluate("S.dis.map(x=>x.name)");bad+=[] if '보리' in names and '옛날이' in names else ['list']
        # 2) 서버 PC가 가져간 뒤 복원 → labreq dis-h1 → 전체 기록 돌아옴
        MODE['take']=True;await pg.wait_for_timeout(1200)
        bad+=[] if 'h1' not in R.get('disq',{}) and 'h1' in ARCH_DIR else ['server took']
        await pg.evaluate("S.disFull={};if(ST.disq&&ST.disq.v)delete ST.disq.v.h1")
        n0=len(LOG);await pg.evaluate("restore('h1')");await pg.wait_for_timeout(5000)
        c=await pg.evaluate("(S.p.care.find(x=>x.id==='h1')||{})");print('restored',{k:(len(v) if isinstance(v,list) else v) for k,v in c.items() if k in('name','logs','tasks','dischargedTs','slim')})
        bad+=[] if c.get('name')=='보리' and len(c.get('logs',[]))==3 and c.get('tasks') and not c.get('dischargedTs') and not c.get('slim') else ['restore full']
        bad+=[] if any('labreq/dis-h1' in x for x in LOG[n0:]) else ['labreq used']
        bad+=[] if not any(x['id']=='h1' for x in await pg.evaluate("S.dis")) else ['removed from list']
        await pg.wait_for_timeout(1500);bad+=[] if 'h1' not in R['discharged_patients'] else ['server list removed']
        # 3) 서버 PC가 기록을 모르면(없음) 복원 안 하고 명단 그대로
        MODE['take']=False;await pg.evaluate("discharge('h2')");await pg.wait_for_timeout(1200)
        R['disq'].pop('h2',None);await pg.evaluate("S.disFull={};if(ST.disq&&ST.disq.v)delete ST.disq.v.h2")
        await pg.evaluate("restore('h2')");await pg.wait_for_timeout(5000)
        st=await pg.evaluate("[!!S.p.care.find(x=>x.id==='h2'),!!S.dis.find(x=>x.id==='h2'),document.querySelector('#toast,.toast')?document.querySelector('#toast,.toast').innerText:'']");print('none',st)
        bad+=[] if st[0]==False and st[1]==True else ['keep list when no record']
        # 4) 같은 세션에서 바로 되돌리기(서버 안 거침)
        await pg.evaluate("S.disFull={};restore('h2')") if False else None
        # 5) 서버에 못 올리면(disq 거부) 명단에 전체 기록을 그대로 둠
        async def deny(route):
            if route.request.method=='PUT' and '/disq/' in route.request.url: return await route.fulfill(status=500,json={"error":"x"})
            return await route.fallback()
        await pg.route(re.compile(r'/disq/'),deny)
        await pg.evaluate("discharge('h3')");await pg.wait_for_timeout(1800)
        d3=R['discharged_patients'].get('h3');print('fallback',d3)
        bad+=[] if d3 and len(d3.get('logs',[]))>=1 and d3.get('tasks') and not d3.get('slim') else ['fallback full']
        # 6) 옛 전체 기록(slim 아님) 복원은 그대로
        await pg.evaluate("restore('old1')");await pg.wait_for_timeout(800)
        c=await pg.evaluate("(S.p.care.find(x=>x.id==='old1')||{})");bad+=[] if c.get('name')=='옛날이' and len(c.get('logs',[]))==3 else ['legacy restore']
        print('errs',errs);bad+=[] if not errs else ['errs']
        srv.cancel();await b.close()
    print('FAIL' if bad else 'ALL OK',bad)
asyncio.run(main())
