# 💉 걸린 약의 투여 방법(SC·IM·IV)은 ✏ 용량·체중을 고쳐도 그대로
# 실행: 저장소 폴더에서 python3 -m http.server 8123 후 python3 tests/rxroute_t.py
import json,re,asyncio,time,sys
exec(open('tests/vitalert_t.py',encoding='utf-8').read().split('now=int(time.time()*1000)')[0].split('\n',2)[2])
now=int(time.time()*1000)
def tk(i,nm,r,f='SID',ev=24): return {"id":i,"name":nm,"due":now+3600000,"every":ev,"c":now,"rx":{"n":"덱사메타손","d":.1,"c":5,"f":f,"i":0,"r":r}}
ROOM={"care_patients":{"h1":{"id":"h1","name":"초코","chartNo":"1","species":"dog","bw":"4","category":"입원","logs":[],"tasks":[
 tk("sc","덱사메타손 SC 0.08mL (0.1mg/kg SID)","SC"),tk("im","덱사메타손 IM 0.08mL (0.1mg/kg SID)","IM"),tk("iv","덱사메타손 IV 0.08mL (0.1mg/kg SID)","IV"),
 tk("hand","덱사메타손 SC 0.08mL (0.1mg/kg SID)","IV"),tk("big","덱사메타손 SC 0.08mL (0.1mg/kg SID)","SC")]}}}
DB.update({"admins":{"UIDtest99ZZ":True},"devices":{"UIDtest99ZZ":{"name":"처치실 PC","ok":True}},"rooms":{}})
ok=True
def check(n,c,info=''):
    global ok
    print(("PASS " if c else "FAIL ")+n+(' · '+str(info) if info!='' else ''));ok=ok and bool(c)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome');errs=[];g=await b.new_page(viewport={'width':1180,'height':820})
        g.on('pageerror',lambda e:errs.append(str(e)));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.route(re.compile(r'^https://'),handle)
        await g.goto('http://localhost:8123/index.html',wait_until='domcontentloaded');await g.wait_for_timeout(1200);DB['rooms'][await g.evaluate("S.code")]=ROOM
        await g.reload(wait_until='domcontentloaded');await g.wait_for_timeout(2500);await g.evaluate("tkOpen('h1');S.hOpen={old:1};tkRender()")
        T=lambda i:g.evaluate("i=>{const t=find('care','h1').tasks.find(t=>t.id===i);return [t.name,t.rx.r]}",i)
        check('설정의 방법은 IV',await g.evaluate("rxCfg().list.find(x=>x.n==='덱사메타손').r")=='IV')
        async def ed(i,d):
            await g.evaluate("i=>{const p=find('care','h1');rxEditOpen(p,p.tasks.find(t=>t.id===i))}",i);await g.wait_for_timeout(300);h=await g.inner_text('#rxEditBox .rxp')
            await g.fill('#rxEditBox #rxD',d);await g.click('#rxEditBox [data-act=rxeditsave]');await g.wait_for_timeout(400);return h.split('닫기')[0]
        for i,r in (('sc','SC'),('im','IM'),('iv','IV'),('hand','SC')):
            h=await ed(i,'0.15');t=await T(i);check(f'✏ 용량 저장 뒤 {i} → {r} 그대로',r in h and t==[f'덱사메타손 {r} 0.12mL (0.15mg/kg SID)',r],(h.strip(),t))
        await ed('big','0.3');op=await g.evaluate("document.querySelector('#rsM').classList.contains('open')");await g.evaluate("rxEditSave({W:[],r:'시험'})");await g.wait_for_timeout(300);t=await T('big')
        check('약 안전 확인 창을 지나 저장해도 SC',op and t==['덱사메타손 SC 0.24mL (0.3mg/kg SID)','SC'],(op,t))
        r=await g.evaluate("(()=>{const p=find('care','h1');p.tasks.find(t=>t.id==='hand').rx.r='IV';return rxReweigh(p,8).map(x=>x.t.id+' '+x.nm.split(' ')[1])})()")
        check('체중을 바꿔 다시 계산해도 그대로(이름만 SC로 고친 약도)',r==['sc SC','im IM','iv IV','hand SC','big SC'],r)
        n=await g.evaluate("(()=>{const x=rxCfg().list.find(x=>x.n==='덱사메타손');return rxName(x,rxCalc(x,4))})()");check('새로 넣는 약은 설정대로 IV',' IV ' in n,n)
        check('errors []',not errs,errs);print('errors',errs);await b.close()
    print('ALL OK' if ok else 'SOME FAILED');raise SystemExit(0 if ok else 1)
asyncio.run(main())
